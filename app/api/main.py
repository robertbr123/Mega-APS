"""API FastAPI ÔÇö Mega APS."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from datetime import date

from app.config import settings
from app.db.connection import ping
from app.indicadores.registry import INDICADORES, COMPONENTES
from app.relatorios import bpa, cadastro, paciente, pse, territorio, alertas, meta, inconsistencias, recalls, pdfgen
from app.relatorios import medicamentos, sisvan, encaminhamentos, idoso, financeiro
from app.relatorios import bolsa_familia, atencao_domiciliar, vulnerabilidade
from app.admin import mvs
from fastapi.responses import Response
from app.api.routes_auth import router as auth_router
from app.api.routes_painel import router as painel_router
from app.api import painel_eventos as _painel_eventos
from app.auth.deps import require_read, require_admin, current_user
from app.auth import users_db
from app.auth.scope import user_scope, filtrar_linhas, paginar
from app import config_store
from app.licenca import iniciar_verificacao_periodica
from app.licenca.middleware import LicencaMiddleware
from app.licenca.rotas import router as licenca_router
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import hashlib
import json
import os

config_store.init()

users_db.init_db()

app = FastAPI(
    title="Mega APS",
    description="Mega APS — Plataforma integrada de gestão da Atenção Primária à Saúde",
    version="0.1.0",
)

# Sub-app que concentra todos os endpoints de API sob /api
api = FastAPI(title="Mega APS API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",
                   "http://localhost:8080", "http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware de licença: bloqueia endpoints se licença inválida
api.add_middleware(LicencaMiddleware)

# Inicia verifica├º├úo peri├│dica da licen├ºa (thread daemon)
@app.on_event("startup")
def _iniciar_licenca() -> None:
    iniciar_verificacao_periodica()
    # Pr├®-aquece o cache de indicadores em background (15s delay)
    from app.indicadores.warmup import iniciar as _warmup
    _warmup()

api.include_router(auth_router)
api.include_router(licenca_router)
api.include_router(painel_router)


@api.get("/pacientes/buscar", dependencies=[Depends(require_read)])
def pac_buscar(q: str, limite: int = 30) -> dict:
    dados = paciente.buscar(q, limite)
    return {"total": len(dados), "linhas": dados}


@api.get("/pacientes/{pec_id}", dependencies=[Depends(require_read)])
def pac_perfil(pec_id: int) -> dict:
    p = paciente.perfil(pec_id)
    if not p:
        raise HTTPException(status_code=404, detail="Paciente n├úo encontrado")
    return p


def _json_with_cache(payload: dict, request: Request, max_age: int = 300, private: bool = False):
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    etag = f'W/"{hashlib.sha1(raw).hexdigest()}"'
    cache_scope = "private" if private else "public"
    headers = {
        "ETag": etag,
        "Cache-Control": f"{cache_scope}, max-age={max_age}",
    }
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    return JSONResponse(payload, headers=headers)


@api.get("/municipio")
def municipio(request: Request):
    """Retorna dados do munic├¡pio.
    Prioridade: 1) estado da licen├ºa (vem do servidor admin ap├│s cadastro)
                2) settings (e-SUS ou .env)
    Popula├º├úo: cache em mem├│ria buscado na API do IBGE quando dispon├¡vel.
    """
    from app.licenca import estado_atual as _lic_estado
    est = _lic_estado()

    ibge = (est.ibge if est.ibge and len(est.ibge) >= 6 else None) or settings.municipio_ibge
    nome = (est.cidade if est.cidade and est.cidade not in ("Aguardando cadastro", "") else None) or settings.municipio_nome
    # Fallback: config_store (salvo durante o cadastro inicial)
    if not nome or nome == "Desconhecido":
        nome = config_store.get_("municipio.nome", settings.municipio_nome) or settings.municipio_nome
    populacao = settings.populacao

    # Busca popula├º├úo na API do IBGE se n├úo tiver localmente
    if ibge and populacao == 0:
        populacao = _buscar_populacao_ibge(ibge)

    payload = {"ibge": ibge, "nome": nome, "populacao": populacao}
    return _json_with_cache(payload, request, max_age=300, private=False)


_pop_cache: dict[str, int] = {}

def _buscar_populacao_ibge(ibge: str) -> int:
    """Consulta a API do IBGE (SIDRA) para obter a popula├º├úo estimada.
    Usa cache em mem├│ria para evitar requests repetidos a cada /municipio."""
    if ibge in _pop_cache:
        return _pop_cache[ibge]
    try:
        from urllib import request as _req
        import json as _json
        # SIDRA tabela 6579 (estimativa populacional) ÔÇö vari├ível 9324
        url = (
            f"https://servicodados.ibge.gov.br/api/v3/agregados/6579"
            f"/periodos/2021/variaveis/9324?localidades=N6[{ibge}]"
        )
        with _req.urlopen(url, timeout=8) as resp:
            data = _json.loads(resp.read().decode("utf-8"))
        series = data[0]["resultados"][0]["series"][0]["serie"]
        # Pega o ├║ltimo ano dispon├¡vel
        pop = int(list(series.values())[-1])
        _pop_cache[ibge] = pop
        return pop
    except Exception:
        pass
    return 0


@api.get("/componentes")
def componentes(request: Request):
    return _json_with_cache(COMPONENTES, request, max_age=3600, private=False)


# ============ Configura├º├Áes ============
@api.get("/config", dependencies=[Depends(require_read)])
def cfg_all() -> dict:
    # Mesclar defaults dos indicadores com overrides
    metas_default = {c.codigo: c.meta for c in INDICADORES.values()}
    overrides = config_store.all_()
    metas = {k: overrides.get(f"meta.{k}", v) for k, v in metas_default.items()}
    return {
        "municipio": {
            "nome":     overrides.get("municipio.nome",     settings.municipio_nome),
            "ibge":     overrides.get("municipio.ibge",     settings.municipio_ibge),
            "populacao":overrides.get("municipio.populacao",settings.populacao),
        },
        "metas": metas,
        "outros": {k: v for k, v in overrides.items() if not k.startswith("meta.") and not k.startswith("municipio.")},
    }


@api.put("/config", dependencies=[Depends(require_admin)])
def cfg_save(body: dict) -> dict:
    # Munic├¡pio
    mun = body.get("municipio") or {}
    for k in ("nome", "ibge", "populacao"):
        if k in mun and mun[k] is not None:
            config_store.set_(f"municipio.{k}", mun[k])
    # Metas
    for cod, m in (body.get("metas") or {}).items():
        if cod in INDICADORES:
            config_store.override_indicator_meta(cod, float(m))
            # Aplica ao runtime: sobrescreve atributo da classe
            INDICADORES[cod].meta = float(m)
    # Outros
    for k, v in (body.get("outros") or {}).items():
        config_store.set_(k, v)
    # Limpa cache de detalhe (pois metas mudaram)
    _CACHE.clear()
    return {"ok": True}


# ============ Medicamentos ============
@api.get("/medicamentos/resumo", dependencies=[Depends(require_read)])
def med_resumo(ini: date, fim: date) -> dict:
    return medicamentos.resumo(str(ini), str(fim))


@api.get("/medicamentos/top", dependencies=[Depends(require_read)])
def med_top(ini: date, fim: date, limite: int = 30) -> dict:
    d = medicamentos.top_medicamentos(str(ini), str(fim), limite)
    return {"total": len(d), "linhas": d}


@api.get("/medicamentos/polifarmacia", dependencies=[Depends(require_read)])
def med_polif(ini: date, fim: date, min_meds: int = 5, limite: int = 500) -> dict:
    d = medicamentos.polifarmacia(str(ini), str(fim), min_meds, limite)
    return {"total": len(d), "min_meds": min_meds, "linhas": d}


@api.get("/medicamentos/prescritor", dependencies=[Depends(require_read)])
def med_presc(ini: date, fim: date) -> dict:
    d = medicamentos.prescritor(str(ini), str(fim))
    return {"total": len(d), "linhas": d}


# ============ SISVAN / Nutri├º├úo ============
@api.get("/sisvan/perfil", dependencies=[Depends(require_read)])
def nut_perfil(ini: date, fim: date) -> dict:
    return sisvan.perfil_nutricional(str(ini), str(fim))


@api.get("/sisvan/obesidade", dependencies=[Depends(require_read)])
def nut_obesidade(ini: date, fim: date) -> dict:
    d = sisvan.obesidade_detalhe(str(ini), str(fim))
    return {"total": len(d), "linhas": d}


@api.get("/sisvan/consumo", dependencies=[Depends(require_read)])
def nut_consumo(ini: date, fim: date) -> dict:
    return sisvan.consumo_alimentar_resumo(str(ini), str(fim))


# ============ Encaminhamentos ============
@api.get("/encaminhamentos/resumo", dependencies=[Depends(require_read)])
def enc_resumo(ini: date, fim: date) -> dict:
    return encaminhamentos.resumo(str(ini), str(fim))


@api.get("/encaminhamentos/por-especialidade", dependencies=[Depends(require_read)])
def enc_esp(ini: date, fim: date) -> dict:
    d = encaminhamentos.por_especialidade(str(ini), str(fim))
    return {"total": len(d), "linhas": d}


@api.get("/encaminhamentos/lista", dependencies=[Depends(require_read)])
def enc_lista(ini: date, fim: date, especialidade: str | None = None, limite: int = 500) -> dict:
    d = encaminhamentos.lista_encaminhamentos(str(ini), str(fim), especialidade, limite)
    return {"total": len(d), "linhas": d}


# ============ Idoso ============
@api.get("/idoso/resumo", dependencies=[Depends(require_read)])
def ido_resumo() -> dict:
    return idoso.resumo()


@api.get("/idoso/fragilidade", dependencies=[Depends(require_read)])
def ido_frag(limite: int = 500) -> dict:
    d = idoso.idosos_fragilidade(limite)
    return {"total": len(d), "linhas": d}


# ============ Financeiro (simulador Previne Brasil) ============
@api.get("/financeiro/simular/{ano}/{quadrimestre}", dependencies=[Depends(require_read)])
def fin_simular(ano: int, quadrimestre: int, equipes: int = 14) -> dict:
    # Usa a lista ISF já em cache (calculada na listagem de indicadores)
    # evitando recalcular todos os indicadores a cada requisição.
    cache_key = f"isf_lista:{ano}:{quadrimestre}"
    cached = _cd.get(cache_key)
    if cached:
        todos = cached.get("indicadores", [])
    else:
        # Cache ausente: calcula somente se necessário
        todos = []
        for codigo, cls in INDICADORES.items():
            try:
                r = _indicador_com_escopo(codigo, ano, quadrimestre, {"role": "admin"})
                r["nota"] = _nota_previne(r.get("valor", 0), r.get("meta", 0), r.get("invertido", False))
                todos.append(r)
            except Exception:
                pass

    # Filtra apenas componentes de qualidade (exclui ISF puro)
    codigos_qual = set()
    for comp in ("QUALIDADE", "SAUDE_BUCAL", "EMULTI", "VINCULO"):
        info = COMPONENTES.get(comp)
        if info:
            codigos_qual.update(info["codigos"])
    ind_qual = [i for i in todos if i.get("codigo") in codigos_qual]

    return financeiro.simular(ind_qual, equipes, settings.populacao)


# ============ Bolsa Fam├¡lia ============
@api.get("/bf/resumo", dependencies=[Depends(require_read)])
def bf_resumo() -> dict:
    return bolsa_familia.resumo()


@api.get("/bf/condicionalidades", dependencies=[Depends(require_read)])
def bf_cond() -> dict:
    return bolsa_familia.resumo_condicionalidades()


@api.get("/bf/gestantes", dependencies=[Depends(require_read)])
def bf_gest(page: int = 1, page_size: int = 50, filtro: str = "todos") -> dict:
    d = bolsa_familia.gestantes_bf_condicionalidade()
    if filtro == "pendentes":
        d = [x for x in d if not x.get("condicionalidade_ok")]
    elif filtro == "atingiu":
        d = [x for x in d if x.get("condicionalidade_ok")]
    return paginar(d, page=page, page_size=page_size)


@api.get("/bf/criancas", dependencies=[Depends(require_read)])
def bf_cri(page: int = 1, page_size: int = 50, filtro: str = "todos") -> dict:
    d = bolsa_familia.criancas_bf_condicionalidade()
    if filtro == "pendentes":
        d = [x for x in d if not x.get("condicionalidade_ok")]
    elif filtro == "atingiu":
        d = [x for x in d if x.get("condicionalidade_ok")]
    return paginar(d, page=page, page_size=page_size)


@api.get("/bf/risco", dependencies=[Depends(require_read)])
def bf_risco(page: int = 1, page_size: int = 50) -> dict:
    d = bolsa_familia.familias_risco(10_000)
    return paginar(d, page=page, page_size=page_size)


# ============ Aten├º├úo Domiciliar ============
@api.get("/ad/resumo", dependencies=[Depends(require_read)])
def ad_resumo() -> dict:
    return atencao_domiciliar.resumo()


@api.get("/ad/pacientes", dependencies=[Depends(require_read)])
def ad_pac(limite: int = 500) -> dict:
    d = atencao_domiciliar.pacientes(limite)
    return {"total": len(d), "linhas": d}


# ============ Vulnerabilidade Territorial ============
@api.get("/vulnerabilidade/social", dependencies=[Depends(require_read)])
def vu_social() -> dict:
    return vulnerabilidade.resumo_social()


@api.get("/vulnerabilidade/microareas", dependencies=[Depends(require_read)])
def vu_ma(page: int = 1, page_size: int = 50, q: str = "") -> dict:
    d = vulnerabilidade.vulnerabilidade_por_microarea()
    if q.strip():
        ql = q.lower().strip()
        d = [x for x in d if
             (x.get("no_unidade_saude") or "").lower().find(ql) >= 0
             or (x.get("no_equipe") or "").lower().find(ql) >= 0
             or str(x.get("microarea") or "") == q.strip()]
    return paginar(d, page=page, page_size=page_size)


# ============ Views Materializadas (admin) ============
@api.get("/admin/mvs/status", dependencies=[Depends(require_admin)])
def mvs_status() -> dict:
    return mvs.status()


# ============ Cache de indicadores ============
@api.get("/admin/indicadores/cache", dependencies=[Depends(require_admin)])
def ind_cache_status() -> dict:
    """Lista entradas do cache de 24h dos indicadores."""
    from app.indicadores import cache_disk as _cd_local
    return {"entradas": _cd_local.status()}


@api.get("/admin/indicadores/cache/warmup-status", dependencies=[Depends(require_admin)])
def ind_cache_warmup_status() -> dict:
    """Retorna status do cache + dispara warmup manual se necess├írio."""
    from app.indicadores import cache_disk as _cd_local
    from app.indicadores.warmup import _periodo_atual, _calcular_periodo
    import threading as _thr
    ano, q = _periodo_atual()
    lista_key = f"isf_lista:{ano}:{q}"
    pronto = _cd_local.get(lista_key) is not None
    return {
        "periodo_atual": f"{ano}/Q{q}",
        "cache_pronto": pronto,
        "entradas": len(_cd_local.status()),
    }


@api.post("/admin/indicadores/cache/aquecer", dependencies=[Depends(require_admin)])
def ind_cache_aquecer(forcar: bool = False) -> dict:
    """Dispara pr├®-aquecimento manual (executa em background)."""
    from app.indicadores.warmup import _periodo_atual, _calcular_periodo
    import threading as _thr
    ano, q = _periodo_atual()
    def _run():
        _calcular_periodo(ano, q, forcar=forcar)
    _thr.Thread(target=_run, daemon=True, name="warmup-manual").start()
    return {"ok": True, "periodo": f"{ano}/Q{q}", "forcar": forcar}


@api.post("/admin/indicadores/cache/invalidar", dependencies=[Depends(require_admin)])
def ind_cache_invalidar(ano: int | None = None, quadrimestre: int | None = None) -> dict:
    """Invalida cache. Se ano+quadrimestre fornecidos, invalida s├│ aquele per├¡odo."""
    from app.indicadores import cache_disk as _cd_local
    if ano and quadrimestre:
        chaves = _cd_local.chaves_periodo(ano, quadrimestre)
        for c in chaves:
            _cd_local.invalidar(c)
        # Limpa tamb├®m mem├│ria
        for k in list(_CACHE.keys()):
            if k.endswith(f":{ano}:{quadrimestre}"):
                _CACHE.pop(k, None)
        return {"ok": True, "invalidadas": chaves}
    _cd_local.invalidar()  # tudo
    _CACHE.clear()
    return {"ok": True, "invalidadas": "todas"}


@api.post("/admin/indicadores/cache/recalcular", dependencies=[Depends(require_admin)])
def ind_cache_recalcular(ano: int, quadrimestre: int) -> dict:
    """Invalida e recalcula todos os detalhes + lista ISF para o per├¡odo."""
    import threading as _thr
    from app.indicadores import cache_disk as _cd_local

    # Invalida primeiro
    for c in _cd_local.chaves_periodo(ano, quadrimestre):
        _cd_local.invalidar(c)
    _cd_local.invalidar(f"isf_lista:{ano}:{quadrimestre}")
    for k in list(_CACHE.keys()):
        if k.endswith(f":{ano}:{quadrimestre}"):
            _CACHE.pop(k, None)

    erros: list[str] = []
    # Recalcula detalhe de cada indicador que suporta
    for codigo, cls in INDICADORES.items():
        if not hasattr(cls, "detalhar"):
            continue
        try:
            linhas = cls(ano, quadrimestre).detalhar() or []
            key = f"detalhe:{codigo}:{ano}:{quadrimestre}"
            _cd_local.set_(key, linhas)
            _CACHE[key] = (time(), linhas)
        except Exception as e:
            erros.append(f"{codigo}: {e}")

    # Recalcula lista ISF
    try:
        listar.__wrapped__(ano, quadrimestre, {"role": "admin", "sub": "__recalculo__"})
    except Exception:
        # Chama diretamente
        resultados = []
        for codigo, cls in INDICADORES.items():
            try:
                r = cls(ano, quadrimestre).calcular().to_dict()
                r["nota"] = _nota_previne(r.get("valor", 0), r.get("meta", 0), r.get("invertido", False))
                resultados.append(r)
            except Exception as e:
                resultados.append({"codigo": codigo, "erro": str(e)})
        notas = [r["nota"] for r in resultados if "nota" in r]
        isf_final = round(sum(notas) / len(notas), 2) if notas else 0.0
        lista = {"ano": ano, "quadrimestre": quadrimestre, "indicadores": resultados,
                 "isf_final": isf_final, "qt_indicadores": len(notas), "escopo": None}
        _cd_local.set_(f"isf_lista:{ano}:{quadrimestre}", lista)

    _painel_eventos.publish("indicadores", {"ano": ano, "quadrimestre": quadrimestre})
    _painel_eventos.publish("alertas", {})
    return {"ok": True, "periodo": f"{ano}/Q{quadrimestre}", "erros": erros}


@api.post("/admin/mvs/criar", dependencies=[Depends(require_admin)])
def mvs_criar() -> dict:
    try:
        return mvs.criar()
    except Exception as e:
        raise HTTPException(500, f"Falha ao criar MVs: {e}")


@api.post("/admin/mvs/refresh", dependencies=[Depends(require_admin)])
def mvs_refresh() -> dict:
    return mvs.refresh()


# Aplicar metas salvas na inicializa├º├úo
for _cod, _cls in INDICADORES.items():
    _override = config_store.get(f"meta.{_cod}")
    if _override is not None:
        _cls.meta = float(_override)


@api.get("/meta/ubs-equipes", dependencies=[Depends(require_read)])
def meta_ubs_equipes() -> dict:
    d = meta.ubs_com_equipes()
    return {"total": len(d), "unidades": d}


@api.get("/indicadores/{componente}/{ano}/{quadrimestre}")
def listar_por_componente(
    componente: str, ano: int, quadrimestre: int,
    user: dict = Depends(current_user),
) -> dict:
    comp = componente.upper()
    info = COMPONENTES.get(comp)
    if not info:
        raise HTTPException(status_code=404, detail=f"Componente {componente} n├úo existe")
    scope = user_scope(user)
    # Cache (memória 5min → disco 24h) SÓ para usuários sem escopo: o resultado é
    # idêntico para todos e o bloco Qualidade custa ~30s a frio (7 SQLs pesados),
    # o que deixava a página "Calculando indicadores..." travada em cada abertura.
    cache_key = f"complist:{comp}:{ano}:{quadrimestre}"
    if not scope:
        cached = _complist_cached_get(cache_key)
        if cached is not None:
            return cached
    resultados = []
    for codigo in info["codigos"]:
        try:
            r = _indicador_com_escopo(codigo, ano, quadrimestre, user)
            r["nota"] = _nota_previne(r.get("valor", 0), r.get("meta", 0), r.get("invertido", False))
            resultados.append(r)
        except Exception as e:
            resultados.append({"codigo": codigo, "erro": str(e)})
    notas = [r["nota"] for r in resultados if "nota" in r]
    final = round(sum(notas) / len(notas), 2) if notas else 0.0
    resposta = {"componente": comp, "nome": info["nome"],
                "modelo": info["modelo"],
                "ano": ano, "quadrimestre": quadrimestre,
                "indicadores": resultados,
                "isf_final": final, "qt_indicadores": len(notas),
                "escopo": scope}
    # Modelo vigente (SIAPS): nota/escore próprios do componente, além do
    # isf_final legado (média Previne, mantido para comparação/compatibilidade).
    if info["modelo"] == "VIGENTE":
        resposta["vigente"] = _agregado_vigente(comp, resultados, ano, quadrimestre)
    # Só cacheia respostas completas (sem erro por indicador) e sem escopo.
    if not scope and not any("erro" in r for r in resultados):
        _complist_cached_set(cache_key, resposta)
    return resposta


def _agregado_vigente(comp: str, resultados: list[dict], ano: int, q: int) -> dict:
    """Agrega o componente pelo modelo vigente.

    - VINCULO: Escore Final CVAT = Cadastro (X) + Acompanhamento (Y), 0–10.
    - QUALIDADE/SAUDE_BUCAL/EMULTI: nota 0–10 = 10·Σ(conceito·peso)/Σ(peso),
      classificada nas bandas do componente (faixas.BANDAS_COMPONENTE).
    """
    from app.indicadores import faixas
    if comp == "VINCULO":
        try:
            from app.indicadores.vinculo import calcular_cvat
            cvat = calcular_cvat(ano, q)
            return {
                "tipo": "CVAT",
                # O CVAT é sempre calculado a nível de MUNICÍPIO (a Nota Metodológica
                # não permite recortar por equipe no star-schema). Marcamos o âmbito
                # para o front deixar claro — sobretudo ao usuário com escopo de equipe,
                # que não deve confundir este número com o da sua equipe.
                "ambito": "municipio",
                "escore": cvat["escore_final"],
                "conceito": cvat["conceito"],
                "conceito_label": cvat["conceito_label"],
                "escore_cadastro": cvat["escore_cadastro"],
                "escore_acompanhamento": cvat["escore_acompanhamento"],
            }
        except Exception as e:
            return {"tipo": "CVAT", "erro": str(e)}
    # Sem nenhum conceito nos resultados (ex.: usuário com escopo de equipe, cujo
    # caminho não recalcula conceito) → não há nota vigente confiável; sinaliza
    # erro para o front ocultar o card em vez de exibir 0,00/Regular enganoso.
    if not any(r.get("conceito") for r in resultados):
        return {"tipo": "QUALIDADE", "erro": "conceito indisponível no escopo atual"}
    nota = faixas.nota_componente(resultados)
    conceito, label = faixas.classificar_componente(comp, nota)
    return {"tipo": "QUALIDADE", "nota": nota,
            "conceito": conceito, "conceito_label": label}


@api.get("/indicadores/codigo/{codigo}/{ano}/{quadrimestre}")
def obter_por_codigo(
    codigo: str, ano: int, quadrimestre: int,
    user: dict = Depends(current_user),
) -> dict:
    return _indicador_com_escopo(codigo, ano, quadrimestre, user)


from functools import lru_cache
from time import time
from app.indicadores import cache_disk as _cd

# Cache 5min em mem├│ria (sess├úo atual) para evitar recomputar entre pagina├º├Áes.
# O cache de 24h em disco (cache_disk) ├® a camada principal.
_CACHE: dict[str, tuple[float, list]] = {}
_CACHE_TTL_MEM = 300.0


def _detalhe_cached(codigo: str, ano: int, q: int) -> list[dict]:
    """Detalhe com 2 camadas: mem├│ria (5 min) ÔåÆ disco (24 h) ÔåÆ banco."""
    key = f"detalhe:{codigo.upper()}:{ano}:{q}"
    now = time()
    # 1) Mem├│ria
    hit = _CACHE.get(key)
    if hit and now - hit[0] < _CACHE_TTL_MEM:
        return hit[1]
    # 2) Disco (24 h)
    cached = _cd.get(key)
    if cached is not None:
        _CACHE[key] = (now, cached)
        return cached
    # 3) Banco
    cls = INDICADORES.get(codigo.upper())
    if not cls or not hasattr(cls, "detalhar"):
        return []
    linhas = cls(ano, q).detalhar() or []
    _cd.set_(key, linhas)
    _CACHE[key] = (now, linhas)
    return linhas


def _complist_cached_get(key: str):
    """Lê o resumo de um componente do cache: memória (5 min) → disco (24 h)."""
    now = time()
    hit = _CACHE.get(key)
    if hit and now - hit[0] < _CACHE_TTL_MEM:
        return hit[1]
    cached = _cd.get(key)
    if cached is not None:
        _CACHE[key] = (now, cached)
        return cached
    return None


def _complist_cached_set(key: str, valor: dict) -> None:
    """Grava o resumo do componente nas duas camadas (mesma política do detalhe)."""
    _cd.set_(key, valor)
    _CACHE[key] = (time(), valor)


def _indicador_com_escopo(codigo: str, ano: int, q: int, user: dict) -> dict:
    """Calcula o indicador aplicando o escopo do usu├írio.

    Se o user n├úo tem escopo ÔåÆ calcula normal (r├ípido).
    Se tem ÔåÆ deriva num/den do detalhe filtrado.
    """
    cls = INDICADORES.get(codigo.upper())
    if not cls:
        raise HTTPException(404, f"Indicador {codigo} n├úo existe")

    scope = user_scope(user)
    if not scope:
        # Sem escopo ÔåÆ c├ílculo original
        return cls(ano, q).calcular().to_dict()

    # Com escopo ÔåÆ filtra detalhe e recalcula
    try:
        linhas = _detalhe_cached(codigo, ano, q)
    except Exception:
        linhas = []
    if not linhas:
        # Sem detalhe dispon├¡vel ÔåÆ fallback para c├ílculo direto
        return cls(ano, q).calcular().to_dict()

    linhas = filtrar_linhas(linhas, scope)
    denom = len(linhas)
    numer = sum(1 for l in linhas if l.get("atingiu"))
    inst = cls(ano, q)
    meta = inst.meta
    from app.indicadores.faixas import escala_indicador, classificar_indicador, CONCEITO_LABEL
    # Escala do valor igual à visão global (base.py): média (ex.: M1) ou percentual.
    if not denom:
        valor = 0.0
    elif escala_indicador(inst.codigo) == "media":
        valor = round(numer / denom, 2)
    else:
        valor = round(100 * numer / denom, 2)
    atingiu = valor <= meta if inst.invertido else valor >= meta
    # Modelo vigente (SIAPS): classifica o valor DA EQUIPE no conceito, para o
    # enfermeiro/médico ver o mesmo modelo do gestor, restrito ao seu vínculo.
    modelo = "LEGADO" if inst.componente == "ISF" else "VIGENTE"
    conceito = conceito_label = ""
    conceito_valor = 0.0
    if modelo == "VIGENTE":
        conceito, conceito_valor = classificar_indicador(inst.codigo, valor, inst.invertido)
        conceito_label = CONCEITO_LABEL.get(conceito, "")
    return {
        "codigo": inst.codigo, "nome": inst.nome,
        "ano": ano, "quadrimestre": q,
        "componente": inst.componente, "bloco": inst.bloco,
        "invertido": inst.invertido,
        "numerador": numer, "denominador": denom,
        "valor": valor, "meta": meta,
        "atingiu_meta": atingiu,
        "modelo": modelo,
        "conceito": conceito, "conceito_label": conceito_label,
        "conceito_valor": conceito_valor,
        "nota_tecnica": inst.nota_tecnica,
        "detalhes": [],
        "calculado_em": date.today().isoformat(),
        "escopado": True,
    }


@api.get("/indicadores/codigo/{codigo}/{ano}/{quadrimestre}/detalhe")
def detalhe_por_codigo(
    codigo: str, ano: int, quadrimestre: int,
    filtro: str = "todos",
    q: str | None = None,
    equipe_ine: str | None = None,
    cnes: str | None = None,
    page: int = 1,
    page_size: int = 50,
    user: dict = Depends(current_user),
) -> dict:
    linhas = _detalhe_cached(codigo, ano, quadrimestre)

    # Filtro por status (suporta os 3 novos + legado)
    if filtro == "pendente":
        linhas = [l for l in linhas if l.get("status") == "pendente" or (not l.get("atingiu") and l.get("status") is None)]
    elif filtro == "nao_alcancou":
        linhas = [l for l in linhas if l.get("status") == "nao_alcancou"]
    elif filtro == "pendentes":  # legado
        linhas = [l for l in linhas if not l.get("atingiu")]
    elif filtro == "atingiu":
        linhas = [l for l in linhas if l.get("atingiu")]
    elif filtro == "sem_consulta":
        linhas = [l for l in linhas if (l.get("qt_consultas") or 0) == 0]

    # Filtros expl├¡citos (dropdowns na UI)
    extra = {"q": q, "equipe_ine": equipe_ine, "cnes": cnes}
    linhas = filtrar_linhas(linhas, extra)

    # Escopo autom├ítico do usu├írio (equipe/UBS vinculadas no perfil)
    scope = user_scope(user)
    linhas = filtrar_linhas(linhas, scope)

    # Contadores por status (somente ap├│s filtros opcionais, n├úo do status)
    contadores = {"atingiu": 0, "pendente": 0, "nao_alcancou": 0, "sem_status": 0}
    for l in linhas:
        st = l.get("status")
        if st in contadores:
            contadores[st] += 1
        elif l.get("atingiu"):
            contadores["atingiu"] += 1
        else:
            contadores["sem_status"] += 1

    pag = paginar(linhas, page=page, page_size=page_size)
    return {
        "codigo": codigo.upper(), "ano": ano, "quadrimestre": quadrimestre,
        "filtro": filtro, "escopo": scope, "contadores": contadores,
        **pag,
    }


@api.get("/indicadores/codigo/{codigo}/{ano}/{quadrimestre}/ranking")
def ranking_por_equipe(
    codigo: str, ano: int, quadrimestre: int,
    por: str = "equipe",  # "equipe" ou "ubs"
    user: dict = Depends(current_user),
) -> dict:
    """Agrupa o detalhe por equipe (ou UBS) e calcula num/den por grupo."""
    linhas = _detalhe_cached(codigo, ano, quadrimestre)
    linhas = filtrar_linhas(linhas, user_scope(user))

    cls = INDICADORES.get(codigo.upper())
    invertido = getattr(cls, "invertido", False) if cls else False
    meta = getattr(cls, "meta", 0.0) if cls else 0.0

    grupos: dict = {}
    for l in linhas:
        if por == "ubs":
            k = l.get("nu_cnes") or "ÔÇö"
            nome = l.get("no_unidade_saude") or "Sem UBS"
            codigo_g = l.get("nu_cnes")
        else:
            k = l.get("nu_ine") or "ÔÇö"
            nome = l.get("no_equipe") or "Sem equipe"
            codigo_g = l.get("nu_ine")
        if k not in grupos:
            grupos[k] = {"codigo": codigo_g, "nome": nome, "numerador": 0, "denominador": 0}
        grupos[k]["denominador"] += 1
        if l.get("atingiu"):
            grupos[k]["numerador"] += 1

    out = []
    for g in grupos.values():
        val = round(100 * g["numerador"] / g["denominador"], 2) if g["denominador"] else 0.0
        atingiu = val <= meta if invertido else val >= meta
        out.append({**g, "valor": val, "meta": meta, "atingiu": atingiu})
    out.sort(key=lambda x: x["valor"], reverse=not invertido)
    for i, g in enumerate(out, 1):
        g["posicao"] = i
    return {"codigo": codigo.upper(), "por": por, "ranking": out}


@api.get("/indicadores/codigo/{codigo}/historico")
def historico_indicador(
    codigo: str,
    quadrimestres: int = 6,
    ate_ano: int | None = None,
    ate_quadrimestre: int | None = None,
    user: dict = Depends(current_user),
) -> dict:
    """S├®rie hist├│rica: ├║ltimos N quadrimestres do indicador (com escopo do user)."""
    from datetime import date as _d
    hoje = _d.today()
    if ate_ano is None:
        ate_ano = hoje.year
    if ate_quadrimestre is None:
        m = hoje.month
        ate_quadrimestre = 1 if m <= 4 else 2 if m <= 8 else 3

    pares = []
    a, q = ate_ano, ate_quadrimestre
    for _ in range(quadrimestres):
        pares.append((a, q))
        q -= 1
        if q == 0: q = 3; a -= 1
    pares.reverse()

    serie = []
    for (a, q) in pares:
        try:
            r = _indicador_com_escopo(codigo, a, q, user)
            serie.append({
                "ano": a, "quadrimestre": q, "label": f"{a}/Q{q}",
                "numerador": r.get("numerador", 0),
                "denominador": r.get("denominador", 0),
                "valor": r.get("valor", 0.0),
                "meta": r.get("meta", 0.0),
                "atingiu": r.get("atingiu_meta", False),
            })
        except Exception as e:
            serie.append({"ano": a, "quadrimestre": q, "label": f"{a}/Q{q}", "erro": str(e)})
    return {"codigo": codigo.upper(), "quadrimestres": quadrimestres, "serie": serie}


@api.get("/indicadores/codigo/{codigo}/{ano}/{quadrimestre}/filtros", dependencies=[Depends(require_read)])
def detalhe_filtros(codigo: str, ano: int, quadrimestre: int, request: Request):
    """Lista distinct de equipes e UBS presentes no detalhe (popula dropdowns)."""
    linhas = _detalhe_cached(codigo, ano, quadrimestre)
    eq = {}
    ubs = {}
    for l in linhas:
        ine = l.get("nu_ine")
        eqn = l.get("no_equipe")
        if ine and ine not in eq:
            eq[ine] = {"nu_ine": ine, "no_equipe": eqn or "", "qt": 0}
        if ine:
            eq[ine]["qt"] += 1
        cnes_ = l.get("nu_cnes")
        usn = l.get("no_unidade_saude")
        if usn:
            key = cnes_ or usn
            if key not in ubs:
                ubs[key] = {"nu_cnes": cnes_, "no_unidade_saude": usn, "qt": 0}
            ubs[key]["qt"] += 1
    payload = {
        "equipes": sorted(eq.values(), key=lambda x: -x["qt"]),
        "unidades": sorted(ubs.values(), key=lambda x: -x["qt"]),
    }
    return _json_with_cache(payload, request, max_age=900, private=True)

@api.get("/", response_class=HTMLResponse)
def index() -> str:
    links = "".join(
        f'<li><a href="/indicadores/isf/2026/1/{cod}">{cod} ÔÇö {cls.nome}</a></li>'
        for cod, cls in INDICADORES.items()
    )
    return f"""
    <!doctype html>
    <html><head><meta charset="utf-8"><title>Mega APS</title>
    <style>body{{font-family:system-ui;margin:2rem;max-width:760px;color:#222}}
    h1{{color:#2c5282}}h2{{margin-top:1.5rem;color:#1a365d}}
    code{{background:#edf2f7;padding:2px 4px;border-radius:3px;font-size:.9em}}
    a{{color:#2b6cb0}}</style>
    </head><body>
    <h1>Mega APS</h1>
    <p>Munic├¡pio: <b>{settings.municipio_nome}</b> (IBGE {settings.municipio_ibge}) ÔÇö Popula├º├úo {settings.populacao:,}</p>

    <h2>Indicadores ISF (Previne Brasil)</h2>
    <ul>{links}</ul>

    <h2>Relat├│rios BPA (produ├º├úo)</h2>
    <ul>
      <li><code>GET /bpa/profissionais?ini=2026-01-01&fim=2026-04-30</code></li>
      <li><code>GET /bpa/procedimentos?ini=2026-01-01&fim=2026-04-30</code></li>
      <li><code>GET /bpa/unidades?ini=2026-01-01&fim=2026-04-30</code></li>
    </ul>

    <h2>Cadastro</h2>
    <ul>
      <li><code>GET /cadastro/resumo</code></li>
      <li><code>GET /cadastro/duplicidades/cpf</code> / <code>/cns</code></li>
      <li><code>GET /cadastro/equipes</code></li>
      <li><code>GET /cadastro/sem-atendimento?meses=12</code></li>
    </ul>

    <h2>Sistema</h2>
    <ul>
      <li><code>GET /health</code></li>
      <li><a href="/docs">/docs</a> ÔÇö Swagger UI</li>
    </ul>
    </body></html>
    """


@api.get("/health")
def health() -> dict:
    try:
        info = ping()
        return {"status": "ok", "db": info.get("db"), "versao": info.get("versao", "")[:80]}
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


def _nota_previne(valor: float, meta: float, invertido: bool = False) -> float:
    """Nota 0-10 por indicador, f├│rmula Previne Brasil:
       - Regulares: nota = min(valor/meta, 1) ├ù 10 (acima da meta = 10)
       - Invertidos (quanto menor melhor): nota = min(meta/valor, 1) ├ù 10 quando valor>0
    """
    if meta is None or meta <= 0:
        return 0.0
    if invertido:
        if not valor or valor <= 0: return 10.0
        return round(min(meta / valor, 1.0) * 10, 2)
    return round(min((valor or 0) / meta, 1.0) * 10, 2)


@api.get("/indicadores/isf/{ano}/{quadrimestre}")
def listar(ano: int, quadrimestre: int, request: Request, user: dict = Depends(current_user)):
    scope = user_scope(user)
    # Cache de 24h s├│ para consultas sem escopo (dados do munic├¡pio inteiro)
    cache_key = f"isf_lista:{ano}:{quadrimestre}"
    if not scope:
        cached = _cd.get(cache_key)
        if cached is not None:
            return _json_with_cache(cached, request, max_age=300, private=True)

    resultados = []
    for codigo, cls in INDICADORES.items():
        try:
            r = _indicador_com_escopo(codigo, ano, quadrimestre, user)
            r["nota"] = _nota_previne(r.get("valor", 0), r.get("meta", 0), r.get("invertido", False))
            resultados.append(r)
        except Exception as e:
            resultados.append({"codigo": codigo, "erro": str(e)})
    notas = [r["nota"] for r in resultados if "nota" in r]
    isf_final = round(sum(notas) / len(notas), 2) if notas else 0.0
    resultado = {"ano": ano, "quadrimestre": quadrimestre, "indicadores": resultados,
                 "isf_final": isf_final, "qt_indicadores": len(notas),
                 "escopo": scope}
    if not scope:
        _cd.set_(cache_key, resultado)
        return _json_with_cache(resultado, request, max_age=300, private=True)
    return resultado


@api.get("/indicadores/isf/{ano}/{quadrimestre}/{codigo}")
def obter(ano: int, quadrimestre: int, codigo: str) -> dict:
    cls = INDICADORES.get(codigo.upper())
    if not cls:
        raise HTTPException(status_code=404, detail=f"Indicador {codigo} n├úo implementado")
    return cls(ano, quadrimestre).calcular().to_dict()


@api.get("/bpa/profissionais", dependencies=[Depends(require_read)])
def bpa_profissionais(ini: date, fim: date) -> dict:
    dados = bpa.producao_por_profissional(ini, fim)
    return {"ini": ini.isoformat(), "fim": fim.isoformat(), "total": len(dados), "linhas": dados}


@api.get("/bpa/procedimentos", dependencies=[Depends(require_read)])
def bpa_procedimentos(ini: date, fim: date) -> dict:
    dados = bpa.producao_por_procedimento(ini, fim)
    return {"ini": ini.isoformat(), "fim": fim.isoformat(), "total": len(dados), "linhas": dados}


@api.get("/bpa/unidades", dependencies=[Depends(require_read)])
def bpa_unidades(ini: date, fim: date) -> dict:
    dados = bpa.producao_por_unidade(ini, fim)
    return {"ini": ini.isoformat(), "fim": fim.isoformat(), "total": len(dados), "linhas": dados}


@api.get("/cadastro/resumo", dependencies=[Depends(require_read)])
def cad_resumo() -> dict:
    return cadastro.resumo()


@api.get("/cadastro/duplicidades/cpf", dependencies=[Depends(require_read)])
def cad_dup_cpf(limite: int = 100) -> dict:
    dados = cadastro.duplicidades_por_cpf(limite)
    return {"total": len(dados), "linhas": dados}


@api.get("/cadastro/duplicidades/cns", dependencies=[Depends(require_read)])
def cad_dup_cns(limite: int = 100) -> dict:
    dados = cadastro.duplicidades_por_cns(limite)
    return {"total": len(dados), "linhas": dados}


@api.get("/cadastro/inconsistencias", dependencies=[Depends(require_read)])
def cad_inconsistencias(busca: str = "", page: int = 1, page_size: int = 50) -> dict:
    return inconsistencias.inconsistencias(busca=busca, page=page, page_size=page_size)


@api.get("/cadastro/duplicidades", dependencies=[Depends(require_read)])
def cad_duplicidades(
    tipo: str = "cpf",
    busca: str = "",
    page: int = 1,
    page_size: int = 50,
) -> dict:
    return cadastro.duplicidades(tipo=tipo, busca=busca, page=page, page_size=page_size)


@api.get("/cadastro/equipes", dependencies=[Depends(require_read)])
def cad_equipes() -> dict:
    dados = cadastro.distribuicao_por_equipe()
    return {"total": len(dados), "linhas": dados}


@api.get("/cadastro/sem-atendimento", dependencies=[Depends(require_read)])
def cad_sem_atendimento(meses: int = 12, limite: int = 200) -> dict:
    dados = cadastro.sem_atendimento_ha_mais_de(meses, limite)
    return {"meses": meses, "total": len(dados), "linhas": dados}


# ============ PSE ============
@api.get("/pse/{ano}/{quadrimestre}", dependencies=[Depends(require_read)])
def pse_indicadores(ano: int, quadrimestre: int) -> dict:
    q = quadrimestre
    ini = date(ano, (q - 1) * 4 + 1, 1)
    fim_m = q * 4
    fim = date(ano, 12, 31) if fim_m == 12 else date(ano, fim_m + 1, 1).replace(day=1)
    if fim_m != 12:
        from datetime import timedelta
        fim = fim - timedelta(days=1)
    return pse.calcular_indicadores(ini, fim)


@api.get("/pse/{ano}/{quadrimestre}/detalhe", dependencies=[Depends(require_read)])
def pse_detalhe(ano: int, quadrimestre: int) -> dict:
    q = quadrimestre
    ini = date(ano, (q - 1) * 4 + 1, 1)
    fim_m = q * 4
    fim = date(ano, 12, 31) if fim_m == 12 else date(ano, fim_m + 1, 1).replace(day=1)
    if fim_m != 12:
        from datetime import timedelta
        fim = fim - timedelta(days=1)
    return {"ini": str(ini), "fim": str(fim), "escolas": pse.detalhe_por_escola(ini, fim)}


# ============ Territ├│rio ============
@api.get("/territorio/resumo", dependencies=[Depends(require_read)])
def ter_resumo() -> dict:
    return territorio.resumo_territorio()


@api.get("/territorio/acs", dependencies=[Depends(require_read)])
def ter_acs() -> dict:
    d = territorio.acs_por_equipe()
    return {"total": len(d), "linhas": d}


@api.get("/territorio/microareas", dependencies=[Depends(require_read)])
def ter_microareas(ine: str | None = None) -> dict:
    d = territorio.microareas_por_equipe(ine)
    return {"total": len(d), "linhas": d}


@api.get("/territorio/familias", dependencies=[Depends(require_read)])
def ter_familias(ine: str | None = None, microarea: str | None = None, limite: int = 300) -> dict:
    d = territorio.familias(ine, microarea, limite)
    return {"total": len(d), "linhas": d}


@api.get("/territorio/visitas-geo", dependencies=[Depends(require_read)])
def ter_visitas_geo(
    ini: date, fim: date,
    ine: str | None = None,
    microarea: str | None = None,
    acs: str | None = None,
    cnes: str | None = None,
    limite: int = 3000,
) -> dict:
    d = territorio.visitas_geo(str(ini), str(fim), ine, microarea, acs, cnes, limite)
    cidadaos = {v["cidadao_id"] for v in d if v.get("cidadao_id")}
    acs_set = {v["acs"] for v in d if v.get("acs")}
    ubs_set = {v["no_unidade_saude"] for v in d if v.get("no_unidade_saude")}
    return {
        "ini": str(ini), "fim": str(fim),
        "total_visitas": len(d),
        "total_cidadaos": len(cidadaos),
        "total_acs": len(acs_set),
        "total_ubs": len(ubs_set),
        "pontos": d,
    }


@api.get("/territorio/acs-geo", dependencies=[Depends(require_read)])
def ter_acs_geo(ini: date, fim: date, cnes: str | None = None) -> dict:
    d = territorio.lista_acs_periodo(str(ini), str(fim), cnes)
    return {"total": len(d), "linhas": d}


@api.get("/territorio/ubs-geo", dependencies=[Depends(require_read)])
def ter_ubs_geo(ini: date, fim: date) -> dict:
    d = territorio.lista_ubs_periodo(str(ini), str(fim))
    return {"total": len(d), "linhas": d}


# ============ Alertas ============
@api.get("/alertas", dependencies=[Depends(require_read)])
def get_alertas() -> dict:
    return {"alertas": alertas.alertas_criticos()}


# ============ Recalls ============
@api.get("/recalls", dependencies=[Depends(require_read)])
def get_recalls_resumo() -> dict:
    return recalls.resumo()


@api.get("/recalls/criancas-12m", dependencies=[Depends(require_read)])
def rec_criancas(dias: int = 30) -> dict:
    d = recalls.criancas_prestes_12m(dias)
    return {"total": len(d), "janela_dias": dias, "linhas": d}


@api.get("/recalls/gestantes-urgente", dependencies=[Depends(require_read)])
def rec_gestantes(sem_max: int = 16) -> dict:
    d = recalls.gestantes_sem_prenatal_urgente(sem_max)
    return {"total": len(d), "semanas_max": sem_max, "linhas": d}


@api.get("/recalls/has-vencer", dependencies=[Depends(require_read)])
def rec_has(dias: int = 30) -> dict:
    d = recalls.has_prestes_vencer(dias)
    return {"total": len(d), "janela_dias": dias, "linhas": d}


@api.get("/recalls/dm-vencer", dependencies=[Depends(require_read)])
def rec_dm(dias: int = 30) -> dict:
    d = recalls.dm_hba1c_prestes_vencer(dias)
    return {"total": len(d), "janela_dias": dias, "linhas": d}


# ============ PDF ============
@api.get("/pdf/indicador/{codigo}/{ano}/{quadrimestre}")
def pdf_indicador(
    codigo: str, ano: int, quadrimestre: int,
    filtro: str = "pendentes",
    equipe_ine: str | None = None,
    cnes: str | None = None,
    user: dict = Depends(current_user),
) -> Response:
    cls = INDICADORES.get(codigo.upper())
    if not cls:
        raise HTTPException(404, "Indicador n├úo existe")
    linhas = _detalhe_cached(codigo, ano, quadrimestre)
    if filtro == "pendentes": linhas = [l for l in linhas if not l.get("atingiu")]
    elif filtro == "atingiu": linhas = [l for l in linhas if l.get("atingiu")]
    linhas = filtrar_linhas(linhas, {"equipe_ine": equipe_ine, "cnes": cnes})
    linhas = filtrar_linhas(linhas, user_scope(user))

    # Info da UBS e equipe escolhidas
    ubs_nome = None; eq_nome = None
    if cnes:
        first = next((l for l in linhas if l.get("nu_cnes") == cnes), None)
        ubs_nome = first.get("no_unidade_saude") if first else cnes
    if equipe_ine:
        first = next((l for l in linhas if l.get("nu_ine") == equipe_ine), None)
        eq_nome = first.get("no_equipe") if first else equipe_ine

    pdf = pdfgen.gerar_pdf_busca_ativa(
        titulo=f"Busca ativa ┬À {codigo.upper()}",
        subtitulo=f"{cls.nome} ÔÇö {ano}/Q{quadrimestre} ÔÇö filtro: {filtro}",
        linhas=linhas, equipe=eq_nome, ubs=ubs_nome,
    )
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'inline; filename="{codigo}-{ano}Q{quadrimestre}-{filtro}.pdf"'})


@api.get("/pdf/recall/{tipo}")
def pdf_recall(tipo: str, user: dict = Depends(current_user)) -> Response:
    mapa = {
        "criancas-12m":       (recalls.criancas_prestes_12m, "Crian├ºas que completam 12 meses", "A├º├úo: agendar vacina├º├úo"),
        "gestantes-urgente":  (recalls.gestantes_sem_prenatal_urgente, "Gestantes sem pr├®-natal", "A├º├úo: agendar 1┬¬ consulta"),
        "has-vencer":         (recalls.has_prestes_vencer, "Hipertensos com consulta prestes a vencer", "A├º├úo: reagendar consulta"),
        "dm-vencer":          (recalls.dm_hba1c_prestes_vencer, "Diab├®ticos com HbA1c a vencer", "A├º├úo: solicitar HbA1c"),
    }
    if tipo not in mapa:
        raise HTTPException(404, "Recall desconhecido")
    fn, titulo, subtit = mapa[tipo]
    linhas = filtrar_linhas(fn(), user_scope(user))
    pdf = pdfgen.gerar_pdf_busca_ativa(titulo=f"Recall ┬À {titulo}", subtitulo=subtit, linhas=linhas)
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'inline; filename="recall-{tipo}.pdf"'})


@api.get("/indicadores/isf/{ano}/{quadrimestre}/{codigo}/detalhe")
def detalhar(
    ano: int,
    quadrimestre: int,
    codigo: str,
    filtro: str = "todos",
) -> dict:
    cls = INDICADORES.get(codigo.upper())
    if not cls or not hasattr(cls, "detalhar"):
        raise HTTPException(status_code=404, detail=f"Detalhe n├úo dispon├¡vel para {codigo}")
    linhas = cls(ano, quadrimestre).detalhar()
    if filtro == "pendentes":
        linhas = [l for l in linhas if not l.get("atingiu")]
    elif filtro == "sem_consulta":
        linhas = [l for l in linhas if (l.get("qt_consultas") or 0) == 0]
    elif filtro == "atingiu":
        linhas = [l for l in linhas if l.get("atingiu")]
    return {
        "codigo": codigo.upper(),
        "ano": ano,
        "quadrimestre": quadrimestre,
        "filtro": filtro,
        "total": len(linhas),
        "linhas": linhas,
    }

# reload


# ============================================================
# SISTEMA ÔÇö vers├úo e atualiza├º├úo autom├ítica
# ============================================================

@api.get("/sistema/versao")
def sistema_versao() -> dict:
    """Retorna vers├úo instalada e, se dispon├¡vel, vers├úo nova para download."""
    from app.licenca.cliente import VERSAO_CLIENTE
    from app.licenca import _estado, _lock
    with _lock:
        versao_disponivel = _estado.versao_disponivel
        url_download = _estado.url_download

    def _parse(v: str):
        try:
            return tuple(int(x) for x in v.strip().split("."))
        except Exception:
            return (0,)

    tem_update = bool(versao_disponivel) and _parse(versao_disponivel) > _parse(VERSAO_CLIENTE)
    return {
        "versao_atual": VERSAO_CLIENTE,
        "versao_disponivel": versao_disponivel,
        "url_download": url_download,
        "tem_atualizacao": tem_update,
    }


@api.post("/sistema/atualizar", dependencies=[Depends(require_admin)])
def sistema_atualizar() -> dict:
    """Dispara o script atualizar.bat em background (apenas admin).
    O script baixa o ZIP da nova vers├úo, extrai, reconstr├│i o frontend e
    reinicia o servidor.
    """
    import os
    import subprocess
    from pathlib import Path
    from app.licenca.cliente import _estado, _lock

    with _lock:
        url_download = _estado.url_download

    if not url_download:
        raise HTTPException(status_code=400, detail="URL de download n├úo configurada no servidor de licen├ºas")

    # Raiz do projeto
    raiz = Path(__file__).resolve().parents[2]
    bat = raiz / "atualizar.bat"

    if not bat.exists():
        raise HTTPException(status_code=500, detail="Script atualizar.bat n├úo encontrado")

    # Escreve URL em arquivo auxiliar (usado pelo bat como fallback)
    (raiz / "update.url").write_text(url_download, encoding="utf-8")

    pid_atual = str(os.getpid())

    # Spawna o bat em nova janela, completamente desacoplado
    subprocess.Popen(
        ["cmd", "/c", "start", "\"Mega APS Updater\"", str(bat), url_download, pid_atual],
        cwd=str(raiz),
        shell=True,
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
    )

    return {
        "ok": True,
        "mensagem": "Atualiza├º├úo iniciada. O servidor ser├í reiniciado em instantes.",
        "url_download": url_download,
    }

# ─────────────────────────────────────────────
# Montagem do sub-app, assets e SPA fallback
# ─────────────────────────────────────────────

# Monta o sub-app de API em /api
app.mount("/api", api)

# Serve o frontend compilado (frontend/dist)
_DIST = Path("./frontend/dist").resolve()
if _DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(_DIST / "assets")), name="assets")

# SPA fallback — deve ser o ULTIMO handler registrado no app principal
@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    index = _DIST / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"error": "frontend nao encontrado"}
