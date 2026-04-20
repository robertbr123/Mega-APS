"""Escopo de acesso por usuário.

Regras:
- admin ou gestor → vê tudo (sem filtro)
- user com equipe_ine preenchido → só vê da equipe
- user com cnes preenchido → só vê da UBS
- user com microarea preenchido → só vê da microárea
- Se nenhum campo estiver preenchido, o user vê tudo (acesso irrestrito — caso
  do médico/enfermeiro que atende em várias UBS)
"""
from __future__ import annotations


def user_scope(user: dict) -> dict:
    """Retorna filtros implícitos do usuário."""
    role = user.get("role")
    # admins e gestores sempre veem tudo
    if role in ("admin", "gestor"):
        return {}
    out: dict = {}
    if user.get("equipe_ine"):
        out["equipe_ine"] = user["equipe_ine"]
    if user.get("cnes"):
        out["cnes"] = user["cnes"]
    if user.get("microarea"):
        out["microarea"] = user["microarea"]
    return out


def filtrar_linhas(linhas: list[dict], filtros: dict) -> list[dict]:
    """Aplica filtros sobre a lista de linhas de detalhe.

    Os detalhes dos indicadores usam as chaves:
        - nu_ine (identifica equipe vinculada ao cidadão)
        - nu_cnes (identifica UBS vinculada)
        - Mas em muitos SQLs só há no_equipe e no_unidade_saude.

    Estratégia: filtrar pelos dois; aceitar case-insensitive.
    """
    if not filtros or not linhas:
        return linhas
    out = linhas
    if filtros.get("equipe_ine"):
        ine = filtros["equipe_ine"]
        out = [l for l in out if l.get("nu_ine") == ine]
    if filtros.get("cnes"):
        cnes = filtros["cnes"]
        out = [l for l in out if l.get("nu_cnes") == cnes]
    if filtros.get("microarea"):
        ma = filtros["microarea"]
        out = [l for l in out if l.get("microarea") == ma or l.get("nu_micro_area") == ma]
    if filtros.get("q"):
        q = filtros["q"].lower().strip()
        if q:
            def match(l):
                for k in ("no_cidadao", "nu_cns", "nu_cpf", "no_equipe", "no_unidade_saude", "telefone"):
                    v = l.get(k)
                    if v and q in str(v).lower():
                        return True
                return False
            out = [l for l in out if match(l)]
    return out


def paginar(linhas: list, page: int = 1, page_size: int = 50) -> dict:
    page = max(1, page)
    page_size = max(1, min(page_size, 500))
    total = len(linhas)
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if page_size else 1,
        "linhas": linhas[start:end],
    }
