"""Endpoints do Painel de Monitoramento (modo videowall).

Todos os dados são agregados da cidade inteira, sem PII.
Aceita autenticação por token kiosk (role=painel, 180 dias) ou usuário logado.
"""
from __future__ import annotations

import secrets
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

from app import config_store
from app.auth.deps import require_admin
from app.auth.security import ALGORITHM, SECRET_KEY, decode_token
from app.auth.users_db import get_user
from app.db.connection import query
from app.indicadores import cache_disk as _cd
from app.indicadores.registry import COMPONENTES, INDICADORES
from app.relatorios import alertas as _alertas

router = APIRouter(prefix="/painel", tags=["painel"])

_oauth = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "painel"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def painel_access(token: Optional[str] = Depends(_oauth)) -> dict:
    """Aceita token kiosk (role=painel) ou usuário autenticado normal."""
    if not token:
        raise HTTPException(401, "Não autenticado")
    payload = decode_token(token)
    if not payload or not payload.get("sub"):
        raise HTTPException(401, "Token inválido")
    if payload.get("role") == "painel":
        return {"role": "painel", "sub": payload["sub"]}
    user = get_user(payload["sub"])
    if not user:
        raise HTTPException(401, "Usuário inexistente")
    user.pop("password_hash", None)
    return user


def _create_kiosk_token(label: str, ttl_days: int = 180) -> str:
    exp = datetime.utcnow() + timedelta(days=ttl_days)
    sub = f"painel:{label}:{secrets.token_hex(4)}"
    return jwt.encode({"sub": sub, "role": "painel", "exp": exp}, SECRET_KEY, algorithm=ALGORITHM)


def _periodo_anterior(ano: int, q: int) -> tuple[int, int]:
    if q == 1:
        return ano - 1, 3
    return ano, q - 1


def _isf_lista_cidade(ano: int, q: int) -> dict:
    """Busca o snapshot agregado (cidade inteira) do cache de 24h."""
    cached = _cd.get(f"isf_lista:{ano}:{q}")
    if cached:
        return cached
    return {"ano": ano, "quadrimestre": q, "indicadores": [], "isf_final": 0.0, "qt_indicadores": 0}


def _agregar_componente(lista: list[dict], comp: str) -> dict:
    inds = [i for i in lista if i.get("componente") == comp and "erro" not in i]
    if not inds:
        return {"componente": comp, "qt": 0, "atingidos": 0, "media": 0.0, "nota": 0.0}
    notas = [i.get("nota", 0) for i in inds]
    medias = [i.get("valor", 0) for i in inds]
    return {
        "componente": comp,
        "qt": len(inds),
        "atingidos": sum(1 for i in inds if i.get("atingiu_meta")),
        "media": round(sum(medias) / len(medias), 2),
        "nota": round(sum(notas) / len(notas), 2),
    }


# ============ Public config (sem auth — front carrega antes do token) ============
@router.get("/config-publica")
def cfg_publica() -> dict:
    """Logo, título e tema do painel — público (sem auth)."""
    municipio_nome = config_store.get("municipio.nome", "")
    return {
        "titulo":     config_store.get("painel.titulo",    municipio_nome or "Atenção Primária à Saúde"),
        "subtitulo":  config_store.get("painel.subtitulo", "Central de Monitoramento — Mega APS"),
        "logo_url":   "/api/painel/logo" if (DATA_DIR / "logo.bin").exists() else None,
        "tema_cor":   config_store.get("painel.tema_cor",  "#005f3a"),
        "tema_cor2":  config_store.get("painel.tema_cor2", "#0066b3"),
        "som_ativo":  bool(config_store.get("painel.som_ativo", True)),
        "rotacao_ms": int(config_store.get("painel.rotacao_ms", 15000)),
    }


@router.get("/logo")
def get_logo():
    """Serve o logo institucional do painel."""
    f = DATA_DIR / "logo.bin"
    if not f.exists():
        raise HTTPException(404, "Logo não configurado")
    mime = config_store.get("painel.logo_mime", "image/png")
    return FileResponse(str(f), media_type=mime)


# ============ Admin: upload e configuração ============
@router.post("/logo", dependencies=[Depends(require_admin)])
async def upload_logo(file: UploadFile = File(...)) -> dict:
    if file.content_type not in ("image/png", "image/jpeg", "image/svg+xml", "image/webp"):
        raise HTTPException(400, "Formato não suportado (use PNG, JPG, SVG ou WebP)")
    data = await file.read()
    if len(data) > 2 * 1024 * 1024:
        raise HTTPException(413, "Arquivo maior que 2MB")
    (DATA_DIR / "logo.bin").write_bytes(data)
    config_store.set_("painel.logo_mime", file.content_type)
    return {"ok": True, "tamanho": len(data), "mime": file.content_type}


@router.delete("/logo", dependencies=[Depends(require_admin)])
def delete_logo() -> dict:
    f = DATA_DIR / "logo.bin"
    if f.exists():
        f.unlink()
    return {"ok": True}


@router.put("/config", dependencies=[Depends(require_admin)])
def cfg_save(body: dict) -> dict:
    for k in ("titulo", "subtitulo", "tema_cor", "tema_cor2"):
        if k in body and body[k] is not None:
            config_store.set_(f"painel.{k}", str(body[k]))
    if "som_ativo" in body:
        config_store.set_("painel.som_ativo", bool(body["som_ativo"]))
    if "rotacao_ms" in body:
        v = max(5_000, min(60_000, int(body["rotacao_ms"])))
        config_store.set_("painel.rotacao_ms", v)
    return {"ok": True}


@router.post("/token", dependencies=[Depends(require_admin)])
def gerar_token(body: dict | None = None) -> dict:
    """Gera token kiosk de longa duração para a TV da central."""
    label = (body or {}).get("label", "tv")
    ttl_days = int((body or {}).get("ttl_days", 180))
    token = _create_kiosk_token(label, ttl_days)
    return {"token": token, "ttl_days": ttl_days, "label": label}


# ============ Dados agregados (cidade inteira) ============
@router.get("/resumo/{ano}/{quadrimestre}")
def resumo(ano: int, quadrimestre: int, _u=Depends(painel_access)) -> dict:
    lista = _isf_lista_cidade(ano, quadrimestre)
    inds = [i for i in lista.get("indicadores", []) if "erro" not in i]

    componentes = [_agregar_componente(inds, c) for c in COMPONENTES.keys()]

    atingidos = sum(1 for i in inds if i.get("atingiu_meta"))
    total = len(inds)

    # Período anterior para tendência
    a_ant, q_ant = _periodo_anterior(ano, quadrimestre)
    lista_ant = _isf_lista_cidade(a_ant, q_ant)
    inds_ant = [i for i in lista_ant.get("indicadores", []) if "erro" not in i]
    isf_ant = lista_ant.get("isf_final", 0.0)

    return {
        "ano": ano,
        "quadrimestre": quadrimestre,
        "calculado_em": lista.get("calculado_em") or date.today().isoformat(),
        "isf_final": lista.get("isf_final", 0.0),
        "isf_anterior": isf_ant,
        "delta_isf": round((lista.get("isf_final", 0.0) or 0) - (isf_ant or 0), 2),
        "qt_indicadores": total,
        "atingidos": atingidos,
        "pct_atingidos": round(100 * atingidos / total, 1) if total else 0.0,
        "componentes": componentes,
        "periodo_anterior": {"ano": a_ant, "quadrimestre": q_ant, "atingidos": sum(1 for i in inds_ant if i.get("atingiu_meta")), "total": len(inds_ant)},
    }


@router.get("/indicadores/{ano}/{quadrimestre}")
def lista_indicadores(ano: int, quadrimestre: int, _u=Depends(painel_access)) -> dict:
    """Lista enxuta dos indicadores p/ exibição em painel (sem PII)."""
    lista = _isf_lista_cidade(ano, quadrimestre)
    out = []
    for i in lista.get("indicadores", []):
        if "erro" in i:
            continue
        out.append({
            "codigo": i.get("codigo"),
            "nome": i.get("nome"),
            "componente": i.get("componente"),
            "valor": i.get("valor", 0),
            "meta": i.get("meta", 0),
            "invertido": i.get("invertido", False),
            "atingiu_meta": i.get("atingiu_meta", False),
            "nota": i.get("nota", 0),
            "numerador": i.get("numerador", 0),
            "denominador": i.get("denominador", 0),
        })
    return {"ano": ano, "quadrimestre": quadrimestre, "indicadores": out}


@router.get("/ranking-ubs/{ano}/{quadrimestre}")
def ranking_ubs(ano: int, quadrimestre: int, limite: int = 10, _u=Depends(painel_access)) -> dict:
    """Top N UBS por nota média (Componente Qualidade — agregado dos detalhes em cache).

    Faz a média das notas dos indicadores que possuem detalhe cacheado, por UBS.
    """
    from app.api.main import _detalhe_cached  # reaproveita a cadeia mem→disco→banco

    # ranking por UBS — varre indicadores que possuem detalhar()
    grupos: dict[str, dict] = {}
    for codigo, cls in INDICADORES.items():
        if not hasattr(cls, "detalhar"):
            continue
        try:
            linhas = _detalhe_cached(codigo, ano, quadrimestre)
        except Exception:
            continue
        meta = float(getattr(cls, "meta", 0.0))
        invertido = bool(getattr(cls, "invertido", False))
        for l in linhas:
            cnes = l.get("nu_cnes")
            if not cnes:
                continue
            g = grupos.setdefault(cnes, {
                "cnes": cnes,
                "no_unidade_saude": l.get("no_unidade_saude") or "—",
                "indicadores": {},
            })
            ind = g["indicadores"].setdefault(codigo, {"num": 0, "den": 0, "meta": meta, "invertido": invertido})
            ind["den"] += 1
            if l.get("atingiu"):
                ind["num"] += 1

    out = []
    for cnes, g in grupos.items():
        notas = []
        atingiu_qt = 0
        for codigo, ind in g["indicadores"].items():
            if not ind["den"]:
                continue
            valor = 100 * ind["num"] / ind["den"]
            m = ind["meta"]
            if m and m > 0:
                if ind["invertido"]:
                    nota = min(m / valor, 1.0) * 10 if valor > 0 else 10.0
                else:
                    nota = min(valor / m, 1.0) * 10
                notas.append(nota)
                if (valor <= m if ind["invertido"] else valor >= m):
                    atingiu_qt += 1
        if not notas:
            continue
        out.append({
            "cnes": cnes,
            "no_unidade_saude": g["no_unidade_saude"],
            "qt_indicadores": len(notas),
            "atingiu_qt": atingiu_qt,
            "nota_media": round(sum(notas) / len(notas), 2),
        })
    out.sort(key=lambda x: x["nota_media"], reverse=True)
    for i, x in enumerate(out, 1):
        x["posicao"] = i
    return {"ano": ano, "quadrimestre": quadrimestre, "total": len(out), "ranking": out[:limite]}


@router.get("/alertas")
def get_alertas(_u=Depends(painel_access)) -> dict:
    return {"alertas": _alertas.alertas_criticos()}


@router.get("/visitas-hoje")
def visitas_hoje(_u=Depends(painel_access)) -> dict:
    """Contagem de visitas ACS hoje + total nos últimos 30 dias (para meter contexto)."""
    r = query("""
        SELECT
          SUM(CASE WHEN t.dt_registro = CURRENT_DATE THEN 1 ELSE 0 END) AS hoje,
          SUM(CASE WHEN t.dt_registro >= CURRENT_DATE - INTERVAL '7 days'  THEN 1 ELSE 0 END) AS sete_dias,
          SUM(CASE WHEN t.dt_registro >= CURRENT_DATE - INTERVAL '30 days' THEN 1 ELSE 0 END) AS trinta_dias,
          COUNT(DISTINCT CASE WHEN t.dt_registro = CURRENT_DATE THEN vd.co_dim_profissional END) AS acs_hoje
        FROM tb_fat_visita_domiciliar vd
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = vd.co_dim_tempo
        WHERE t.dt_registro >= CURRENT_DATE - INTERVAL '30 days'
    """)
    base = (r[0] if r else {}) or {}
    return {
        "hoje":         int(base.get("hoje") or 0),
        "sete_dias":    int(base.get("sete_dias") or 0),
        "trinta_dias":  int(base.get("trinta_dias") or 0),
        "acs_ativos_hoje": int(base.get("acs_hoje") or 0),
    }


@router.get("/cadastro-resumo")
def cadastro_resumo(_u=Depends(painel_access)) -> dict:
    """Total de cidadãos cadastrados, gestantes ativas, hipertensos e diabéticos."""
    r = query("""
        SELECT
          (SELECT COUNT(*) FROM tb_fat_cidadao_pec
            WHERE COALESCE(st_deletar,0)=0 AND COALESCE(st_faleceu,0)=0) AS cidadaos,
          (SELECT COUNT(DISTINCT co_fat_cidadao_pec) FROM tb_fat_rel_op_gestante
            WHERE dt_inicio_gestacao <= CURRENT_DATE
              AND (dt_inicio_puerperio IS NULL OR dt_inicio_puerperio > CURRENT_DATE - INTERVAL '40 days')) AS gestantes,
          (SELECT COUNT(DISTINCT co_fat_cidadao_pec) FROM tb_fat_rel_op_risco_cardio
            WHERE dt_hiprtnsao_arterial_fci_sim IS NOT NULL OR dt_hipertensao_arterial_fai IS NOT NULL) AS hipertensos,
          (SELECT COUNT(DISTINCT co_fat_cidadao_pec) FROM tb_fat_rel_op_risco_cardio
            WHERE dt_diabetes_fci_sim IS NOT NULL OR dt_diabetes_fai IS NOT NULL) AS diabeticos
    """)
    base = (r[0] if r else {}) or {}
    return {
        "cidadaos":    int(base.get("cidadaos") or 0),
        "gestantes":   int(base.get("gestantes") or 0),
        "hipertensos": int(base.get("hipertensos") or 0),
        "diabeticos":  int(base.get("diabeticos") or 0),
    }


@router.get("/tendencia/{ano}/{quadrimestre}")
def tendencia(ano: int, quadrimestre: int, _u=Depends(painel_access)) -> dict:
    """ISF dos últimos 4 quadrimestres (cidade inteira)."""
    serie = []
    a, q = ano, quadrimestre
    pares = []
    for _ in range(4):
        pares.append((a, q))
        if q == 1: a -= 1; q = 3
        else:      q -= 1
    pares.reverse()
    for (aa, qq) in pares:
        l = _isf_lista_cidade(aa, qq)
        inds = [i for i in l.get("indicadores", []) if "erro" not in i]
        atingidos = sum(1 for i in inds if i.get("atingiu_meta"))
        total = len(inds)
        serie.append({
            "ano": aa, "quadrimestre": qq, "label": f"{aa}/Q{qq}",
            "isf_final": l.get("isf_final", 0.0),
            "atingidos": atingidos, "total": total,
            "pct_atingidos": round(100 * atingidos / total, 1) if total else 0.0,
        })
    return {"serie": serie}
