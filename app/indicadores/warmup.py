"""Pré-aquecimento do cache de indicadores.

Calcula todos os indicadores e detalhes do período corrente em background,
de modo que quando o usuário abrir a página o dado já esteja no cache.

Estratégia:
- No startup: aguarda 15s (para o servidor estabilizar) e calcula o período atual.
- Agendamento diário às 3h: recalcula para manter o cache sempre fresco.
- Se o banco não estiver disponível, tenta novamente a cada 5 min por até 1h.
"""
from __future__ import annotations

import threading
import logging
from datetime import date, datetime
from time import sleep, time

from app.indicadores import cache_disk as cd

log = logging.getLogger("mega.warmup")


def _periodo_atual() -> tuple[int, int]:
    """Retorna (ano, quadrimestre) do período corrente."""
    hoje = date.today()
    q = (hoje.month - 1) // 4 + 1  # Jan-Abr=1, Mai-Ago=2, Set-Dez=3
    return hoje.year, q


def _calcular_periodo(ano: int, quadrimestre: int, forcar: bool = False) -> dict:
    """Calcula detalhes + lista ISF e armazena no cache de disco.

    Se forcar=False, pula entradas que já existem e não expiraram.
    Retorna dict com resultado.
    """
    from app.indicadores.registry import INDICADORES
    from time import time as _time

    t0 = _time()
    calculados: list[str] = []
    pulados: list[str] = []
    erros: list[str] = []

    # 1) Detalhe de cada indicador
    for codigo, cls in INDICADORES.items():
        if not hasattr(cls, "detalhar"):
            continue
        key = f"detalhe:{codigo}:{ano}:{quadrimestre}"
        if not forcar and cd.get(key) is not None:
            pulados.append(codigo)
            continue
        try:
            linhas = cls(ano, quadrimestre).detalhar() or []
            cd.set_(key, linhas)
            calculados.append(codigo)
        except Exception as e:
            erros.append(f"{codigo}: {e}")
            log.warning("warmup detalhe %s falhou: %s", codigo, e)

    # 2) Lista ISF (resumo)
    lista_key = f"isf_lista:{ano}:{quadrimestre}"
    if forcar or cd.get(lista_key) is None:
        try:
            resultados = []
            for codigo, cls in INDICADORES.items():
                try:
                    r = cls(ano, quadrimestre).calcular().to_dict()
                    from app.api.main import _nota_previne
                    r["nota"] = _nota_previne(r.get("valor", 0), r.get("meta", 0), r.get("invertido", False))
                    resultados.append(r)
                except Exception as e:
                    resultados.append({"codigo": codigo, "erro": str(e)})
            notas = [r["nota"] for r in resultados if "nota" in r]
            isf_final = round(sum(notas) / len(notas), 2) if notas else 0.0
            lista = {
                "ano": ano, "quadrimestre": quadrimestre,
                "indicadores": resultados,
                "isf_final": isf_final,
                "qt_indicadores": len(notas),
                "escopo": None,
            }
            cd.set_(lista_key, lista)
            calculados.append("isf_lista")
        except Exception as e:
            erros.append(f"isf_lista: {e}")
            log.warning("warmup isf_lista falhou: %s", e)

    # 3) Resumo por componente — popula o cache 'complist:' que as páginas de
    #    componente usam (Qualidade custa ~30s a frio; assim ninguém espera).
    try:
        from app.indicadores.registry import COMPONENTES
        from app.api import main as _apimain
        for comp in COMPONENTES:
            ckey = f"complist:{comp}:{ano}:{quadrimestre}"
            if forcar:  # recálculo noturno: descarta o cache velho antes de refazer
                cd.invalidar(ckey)
                _apimain._CACHE.pop(ckey, None)
            elif cd.get(ckey) is not None:
                pulados.append(f"comp:{comp}")
                continue
            try:
                _apimain.listar_por_componente(comp, ano, quadrimestre, user={})
                calculados.append(f"comp:{comp}")
            except Exception as e:
                erros.append(f"comp:{comp}: {e}")
                log.warning("warmup comp %s falhou: %s", comp, e)
    except Exception as e:
        erros.append(f"componentes: {e}")
        log.warning("warmup componentes falhou: %s", e)

    ms = int((_time() - t0) * 1000)
    log.info(
        "warmup %d/Q%d: %d calculados, %d pulados, %d erros, %dms",
        ano, quadrimestre, len(calculados), len(pulados), len(erros), ms,
    )
    # Notifica o painel (SSE) que os indicadores foram recalculados
    try:
        from app.api import painel_eventos
        painel_eventos.publish("indicadores", {"ano": ano, "quadrimestre": quadrimestre, "calculados": len(calculados)})
        painel_eventos.publish("alertas", {})
    except Exception:
        pass
    return {"calculados": calculados, "pulados": pulados, "erros": erros, "ms": ms}


def _loop_warmup() -> None:
    """Thread daemon: aquece no startup e reagenda diariamente às 3h."""
    # Aguarda 15s para o servidor subir e o banco conectar
    sleep(15)

    tentativas = 0
    while True:
        try:
            from app.db.connection import ping as db_ping
            db_ping()
            break  # banco disponível
        except Exception:
            tentativas += 1
            if tentativas >= 12:  # 12 × 5min = 1h
                log.error("warmup: banco indisponível após 1h — abortando pré-aquecimento inicial")
                return
            log.info("warmup: banco indisponível, nova tentativa em 5 min (%d/12)", tentativas)
            sleep(300)

    # Cálculo inicial
    ano, q = _periodo_atual()
    log.info("warmup: iniciando pré-aquecimento para %d/Q%d", ano, q)
    _calcular_periodo(ano, q, forcar=False)

    # Agendamento diário às 3h
    while True:
        agora = datetime.now()
        # Próximas 3h
        proximas_3h = agora.replace(hour=3, minute=0, second=0, microsecond=0)
        if proximas_3h <= agora:
            from datetime import timedelta
            proximas_3h = proximas_3h + timedelta(days=1)
        espera = (proximas_3h - agora).total_seconds()
        log.info("warmup: próximo recálculo em %.1fh (às 03:00)", espera / 3600)
        sleep(espera)

        ano, q = _periodo_atual()
        log.info("warmup: recálculo noturno %d/Q%d", ano, q)
        try:
            _calcular_periodo(ano, q, forcar=True)
        except Exception as e:
            log.error("warmup: recálculo noturno falhou: %s", e)


def iniciar() -> None:
    """Inicia a thread de warmup como daemon (não bloqueia o servidor)."""
    t = threading.Thread(target=_loop_warmup, daemon=True, name="indicadores-warmup")
    t.start()
    log.info("warmup: thread iniciada")
