"""Detecção de inconsistências no cadastro do e-SUS."""
from __future__ import annotations
from app.db.connection import query


def _valida_cpf(cpf: str | None) -> bool:
    if not cpf: return False
    n = ''.join(c for c in cpf if c.isdigit())
    if len(n) != 11 or n == n[0] * 11:
        return False
    for i in (9, 10):
        soma = sum(int(n[j]) * (i + 1 - j) for j in range(i))
        dv = (soma * 10) % 11
        if dv == 10: dv = 0
        if dv != int(n[i]):
            return False
    return True


def _valida_cns(cns: str | None) -> bool:
    if not cns: return False
    n = ''.join(c for c in cns if c.isdigit())
    if len(n) != 15: return False
    # CNS começando em 1, 2, 7, 8 ou 9 — regras ligeiramente diferentes
    if n[0] in ("1", "2"):
        soma = sum(int(n[i]) * (15 - i) for i in range(11))
        resto = soma % 11
        dv = 11 - resto
        if dv == 11: dv = 0
        if dv == 10:
            soma += 2
            resto = soma % 11
            dv = 11 - resto
            if dv == 11: dv = 0
            final = f"{n[:11]}001{dv}"
        else:
            final = f"{n[:11]}000{dv}"
        return final == n
    elif n[0] in ("7", "8", "9"):
        soma = sum(int(n[i]) * (15 - i) for i in range(15))
        return soma % 11 == 0
    return False


def inconsistencias(busca: str = "", page: int = 1, page_size: int = 50) -> dict:
    """Lista cidadãos com inconsistências no cadastro."""
    filtro_busca = ""
    params: dict = {}
    if busca.strip():
        filtro_busca = """ AND (
            UPPER(c.no_cidadao) LIKE UPPER(%(q)s)
         OR c.nu_cpf_cidadao LIKE %(qx)s
         OR TRIM(c.nu_cns) LIKE %(qx)s
        )"""
        params["q"] = f"%{busca.strip()}%"
        params["qx"] = f"%{busca.replace('.', '').replace('-', '').replace(' ', '').strip()}%"

    rows = query(f"""
        SELECT
            c.co_seq_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            t.dt_registro AS dt_nascimento,
            c.st_faleceu,
            us.no_unidade_saude, us.nu_cnes,
            eq.no_equipe, eq.nu_ine,
            c.co_dim_equipe_vinc
        FROM tb_fat_cidadao_pec c
        LEFT JOIN tb_dim_tempo t       ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        LEFT JOIN tb_dim_equipe eq     ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
        WHERE COALESCE(c.st_deletar, 0) = 0
          {filtro_busca}
        ORDER BY c.no_cidadao
    """, params)

    from datetime import date
    hoje = date.today()

    linhas = []
    for r in rows:
        problemas = []
        nome = (r.get("no_cidadao") or "").strip()
        if not nome:
            problemas.append("Nome vazio")
        elif len(nome) < 3:
            problemas.append("Nome muito curto")
        elif len(nome.split()) < 2:
            problemas.append("Sem sobrenome")

        dn = r.get("dt_nascimento")
        if dn is None:
            problemas.append("Sem data de nascimento")
        else:
            if dn > hoje:
                problemas.append(f"Data de nascimento futura ({dn})")
            else:
                idade = hoje.year - dn.year
                if (hoje.month, hoje.day) < (dn.month, dn.day): idade -= 1
                if idade > 115:
                    problemas.append(f"Idade implausível ({idade}a)")

        cpf = r.get("nu_cpf")
        if cpf and not _valida_cpf(cpf):
            problemas.append(f"CPF inválido ({cpf})")

        cns = r.get("nu_cns")
        if cns and not _valida_cns(cns):
            problemas.append(f"CNS inválido")

        if not r.get("co_dim_equipe_vinc") or r.get("co_dim_equipe_vinc") == 1:
            problemas.append("Sem equipe vinculada")

        if not cpf and not cns:
            problemas.append("Sem CPF nem CNS")

        if problemas:
            linhas.append({**r, "problemas": problemas})

    # Paginação
    total = len(linhas)
    page = max(1, page)
    page_size = max(1, min(page_size, 500))
    start = (page - 1) * page_size
    end = start + page_size

    # Contadores por tipo para dashboard
    contadores: dict[str, int] = {}
    for l in linhas:
        for p in l["problemas"]:
            key = p.split("(")[0].strip() if "(" in p else p
            contadores[key] = contadores.get(key, 0) + 1

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if page_size else 1,
        "contadores": contadores,
        "linhas": linhas[start:end],
    }
