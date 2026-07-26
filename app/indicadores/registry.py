"""Registry central de todos os indicadores — ISF + Componente Qualidade + Vínculo."""
from __future__ import annotations

# Bloco ISF — Previne Brasil (original)
from app.indicadores.isf_01_prenatal      import IndicadorISF01
from app.indicadores.isf_02_sifilis_hiv   import IndicadorISF02
from app.indicadores.isf_03_bucal_gestante import IndicadorISF03
from app.indicadores.isf_04_vacina        import IndicadorISF04
from app.indicadores.isf_05_citopatologico import IndicadorISF05
from app.indicadores.isf_06_hipertensao   import IndicadorISF06
from app.indicadores.isf_07_diabetes      import IndicadorISF07

# Bloco C — Qualidade eSF/eAP (SIAPS 2026)
from app.indicadores.qualidade_c import (
    IndicadorC1, IndicadorC2, IndicadorC3, IndicadorC4,
    IndicadorC5, IndicadorC6, IndicadorC7,
)

# Bloco B — Saúde Bucal eSB
from app.indicadores.qualidade_b import (
    IndicadorB1, IndicadorB2, IndicadorB3,
    IndicadorB4, IndicadorB5, IndicadorB6,
)

# Bloco M — eMulti
from app.indicadores.qualidade_m import IndicadorM1, IndicadorM2

# Componente Vínculo (CVAT)
from app.indicadores.vinculo import IndicadorV1, IndicadorV2, IndicadorV3


CLASSES = [
    IndicadorISF01, IndicadorISF02, IndicadorISF03, IndicadorISF04,
    IndicadorISF05, IndicadorISF06, IndicadorISF07,
    IndicadorC1, IndicadorC2, IndicadorC3, IndicadorC4, IndicadorC5, IndicadorC6, IndicadorC7,
    IndicadorB1, IndicadorB2, IndicadorB3, IndicadorB4, IndicadorB5, IndicadorB6,
    IndicadorM1, IndicadorM2,
    IndicadorV1, IndicadorV2, IndicadorV3,
]

INDICADORES = {cls.codigo: cls for cls in CLASSES}


COMPONENTES = {
    "ISF":         {"nome": "ISF — Previne Brasil",                    "modelo": "LEGADO",  "codigos": [c.codigo for c in CLASSES if c.componente == "ISF"]},
    "QUALIDADE":   {"nome": "Qualidade eSF/eAP",                       "modelo": "VIGENTE", "codigos": [c.codigo for c in CLASSES if c.componente == "QUALIDADE"]},
    "SAUDE_BUCAL": {"nome": "Saúde Bucal eSB",                         "modelo": "VIGENTE", "codigos": [c.codigo for c in CLASSES if c.componente == "SAUDE_BUCAL"]},
    "EMULTI":      {"nome": "eMulti (multiprofissionais)",             "modelo": "VIGENTE", "codigos": [c.codigo for c in CLASSES if c.componente == "EMULTI"]},
    "VINCULO":     {"nome": "Vínculo e Acompanhamento Territorial",    "modelo": "VIGENTE", "codigos": [c.codigo for c in CLASSES if c.componente == "VINCULO"]},
}
