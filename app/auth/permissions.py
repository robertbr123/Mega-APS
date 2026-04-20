"""Matriz de permissões e descrição dos perfis do Mega APS.

Esta matriz é a fonte única de verdade: é consumida pelo endpoint
`/auth/perfis` (frontend admin) e serve de referência p/ o que cada role
pode ver/fazer no sistema.
"""
from __future__ import annotations


# Descrição amigável de cada perfil (para UI)
PERFIS: dict[str, dict] = {
    "admin": {
        "nome": "Administrador",
        "descricao": "Acesso total ao sistema. Gerencia usuários, configurações, views materializadas e auditoria.",
        "icone": "Shield",
        "cor": "rose",
    },
    "gestor": {
        "nome": "Gestor(a) Municipal",
        "descricao": "Secretário(a) de Saúde ou gestor(a) da APS. Vê todos os indicadores, relatórios e rankings. Não edita usuários.",
        "icone": "Briefcase",
        "cor": "indigo",
    },
    "medico": {
        "nome": "Médico(a)",
        "descricao": "Profissional médico(a) da ESF. Acesso clínico a pacientes, indicadores e BPA da sua equipe.",
        "icone": "Stethoscope",
        "cor": "brand",
    },
    "enfermeiro": {
        "nome": "Enfermeiro(a)",
        "descricao": "Enfermeiro(a) da ESF. Acesso clínico a pacientes, indicadores e busca ativa da sua equipe.",
        "icone": "HeartPulse",
        "cor": "emerald",
    },
    "odonto": {
        "nome": "Cirurgião-Dentista",
        "descricao": "Profissional da Saúde Bucal (eSB). Foco em indicadores odontológicos e pacientes.",
        "icone": "Smile",
        "cor": "cyan",
    },
    "tecnico": {
        "nome": "Técnico(a) de Enfermagem",
        "descricao": "Técnico(a) de enfermagem da equipe. Acesso de leitura a pacientes e listas de busca ativa.",
        "icone": "Clipboard",
        "cor": "amber",
    },
    "acs": {
        "nome": "Agente Comunitário (ACS)",
        "descricao": "Agente comunitário de saúde. Foco no território (microárea) — famílias, visitas, vulnerabilidade.",
        "icone": "UsersRound",
        "cor": "orange",
    },
}


# Matriz de permissões: cada permissão tem um código curto e é marcada como True
# para cada role que a possui.
PERMISSOES: list[dict] = [
    # --- Indicadores ---
    {"grupo": "Indicadores",   "codigo": "indicadores.view",   "nome": "Ver indicadores (ISF, Qualidade, Saúde Bucal, eMulti, Vínculo)",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico"}},
    {"grupo": "Indicadores",   "codigo": "indicadores.detalhe","nome": "Ver lista nominal (pacientes por indicador)",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto"}},
    {"grupo": "Indicadores",   "codigo": "indicadores.pdf",    "nome": "Exportar PDF/Excel de indicadores",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto"}},
    # --- Pacientes ---
    {"grupo": "Pacientes",     "codigo": "pacientes.buscar",   "nome": "Buscar pacientes",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico", "acs"}},
    {"grupo": "Pacientes",     "codigo": "pacientes.ficha",    "nome": "Ver ficha completa do paciente",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico"}},
    {"grupo": "Pacientes",     "codigo": "pacientes.duplicados","nome": "Ver/resolver cadastros duplicados",
     "roles": {"admin", "gestor"}},
    # --- Território ---
    {"grupo": "Território",    "codigo": "territorio.view",    "nome": "Ver território (UBS, equipes, microáreas, famílias)",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico", "acs"}},
    {"grupo": "Território",    "codigo": "mapa.visitas",       "nome": "Ver mapa de visitas GPS",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "acs"}},
    {"grupo": "Território",    "codigo": "vulnerabilidade",    "nome": "Ver vulnerabilidade territorial",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "acs"}},
    # --- Relatórios ---
    {"grupo": "Relatórios",    "codigo": "bpa.view",           "nome": "Ver BPA (produção)",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto"}},
    {"grupo": "Relatórios",    "codigo": "financeiro.view",    "nome": "Ver simulador financeiro Previne Brasil",
     "roles": {"admin", "gestor"}},
    {"grupo": "Relatórios",    "codigo": "bf.view",            "nome": "Ver condicionalidades Bolsa Família",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "acs"}},
    {"grupo": "Relatórios",    "codigo": "pse.view",           "nome": "Ver indicadores PSE (Saúde na Escola)",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto"}},
    # --- Atendimento ---
    {"grupo": "Atendimento",   "codigo": "recalls.view",       "nome": "Ver listas de busca ativa (recalls)",
     "roles": {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico", "acs"}},
    {"grupo": "Atendimento",   "codigo": "encaminhamentos",    "nome": "Ver encaminhamentos especializados",
     "roles": {"admin", "gestor", "medico", "enfermeiro"}},
    {"grupo": "Atendimento",   "codigo": "medicamentos",       "nome": "Ver dispensação de medicamentos",
     "roles": {"admin", "gestor", "medico", "enfermeiro"}},
    {"grupo": "Atendimento",   "codigo": "atencao_domiciliar", "nome": "Ver atenção domiciliar (AD)",
     "roles": {"admin", "gestor", "medico", "enfermeiro"}},
    {"grupo": "Atendimento",   "codigo": "idoso",              "nome": "Ver acompanhamento do idoso (IVCF)",
     "roles": {"admin", "gestor", "medico", "enfermeiro"}},
    {"grupo": "Atendimento",   "codigo": "nutricao",           "nome": "Ver SISVAN (estado nutricional)",
     "roles": {"admin", "gestor", "medico", "enfermeiro"}},
    # --- Admin ---
    {"grupo": "Administração", "codigo": "usuarios.listar",    "nome": "Listar usuários",
     "roles": {"admin"}},
    {"grupo": "Administração", "codigo": "usuarios.criar",     "nome": "Criar/editar usuários e resetar senhas",
     "roles": {"admin"}},
    {"grupo": "Administração", "codigo": "perfis.view",        "nome": "Ver e gerenciar perfis e permissões",
     "roles": {"admin"}},
    {"grupo": "Administração", "codigo": "configuracoes",      "nome": "Editar configurações do município",
     "roles": {"admin"}},
    {"grupo": "Administração", "codigo": "admin.mvs",          "nome": "Gerenciar views materializadas",
     "roles": {"admin"}},
    {"grupo": "Administração", "codigo": "auditoria",          "nome": "Ver trilha de auditoria",
     "roles": {"admin"}},
]


def _tem_permissao(role: str, codigo: str, default_roles: set[str], overrides: dict[tuple[str, str], int]) -> bool:
    """Retorna se role tem permissão, considerando overrides do SQLite."""
    if (role, codigo) in overrides:
        return bool(overrides[(role, codigo)])
    return role in default_roles


def listar_perfis() -> list[dict]:
    """Retorna lista de perfis com suas permissões (aplicando overrides do DB)."""
    from app.auth.users_db import get_role_overrides
    overrides = get_role_overrides()
    out = []
    for role, info in PERFIS.items():
        permissoes = [
            p["codigo"] for p in PERMISSOES
            if _tem_permissao(role, p["codigo"], p["roles"], overrides)
        ]
        out.append({
            "role": role,
            "nome": info["nome"],
            "descricao": info["descricao"],
            "icone": info["icone"],
            "cor": info["cor"],
            "qt_permissoes": len(permissoes),
            "permissoes": permissoes,
        })
    return out


def listar_permissoes() -> list[dict]:
    """Retorna catálogo de todas as permissões com os roles atuais (com overrides)."""
    from app.auth.users_db import get_role_overrides
    overrides = get_role_overrides()
    out = []
    for p in PERMISSOES:
        roles_atuais = sorted([
            r for r in PERFIS.keys()
            if _tem_permissao(r, p["codigo"], p["roles"], overrides)
        ])
        out.append({
            "grupo": p["grupo"],
            "codigo": p["codigo"],
            "nome": p["nome"],
            "roles": roles_atuais,
            "roles_default": sorted(p["roles"]),  # para mostrar "foi modificado"
        })
    return out


def tem_permissao(role: str, codigo: str) -> bool:
    """Checa se um role tem uma permissão específica (respeita overrides)."""
    from app.auth.users_db import get_role_overrides
    overrides = get_role_overrides()
    perm = next((p for p in PERMISSOES if p["codigo"] == codigo), None)
    if not perm:
        return False
    return _tem_permissao(role, codigo, perm["roles"], overrides)
