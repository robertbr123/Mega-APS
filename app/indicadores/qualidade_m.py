"""Bloco M — Equipes Multiprofissionais eMulti (M1-M2).

Referência: Portaria GM/MS 635/2023 + NT SAPS/MS 2025 — Componente Qualidade.

- M1: Média de atendimentos por pessoa assistida pela eMulti
- M2: Ações interprofissionais realizadas pela eMulti (compartilhadas com eSF/eAP)

Identificação de eMulti: CBOs específicos (2515*, 2516*, 2235*, 2234*, 2236*, 2237*,
2238*, 2239*, 2241*, 2242*, 2515*, 2516*, 2521*, 2522*, 2515*) — genericamente,
profissionais que NÃO são médicos nem enfermeiros da ESF e estão vinculados a
equipe nu_ine com prefixo eMulti. Aproximação: CBOs de psicologia, fisioterapia,
nutrição, fonoaudiologia, assistência social, terapia ocupacional.
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


# CBOs típicos de eMulti
CBO_EMULTI_PREFIXES = (
    "2515",  # Psicólogos
    "2516",  # Assistentes sociais
    "2236",  # Fisioterapeutas
    "2238",  # Fonoaudiólogos
    "2237",  # Nutricionistas
    "2239",  # Terapeutas ocupacionais
    "2232",  # Dentistas (quando em eMulti SB)
    "2241",  # Educador físico
    "2252",  # Psiquiatras
    "2515",
)

PAC_JOINS = """
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = gp.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
"""

PAC_COLS = """
    gp.co_fat_cidadao_pec AS id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes
"""


class _BaseM(IndicadorBase):
    componente = "EMULTI"
    bloco = "M"
    nota_tecnica = "NT SAPS/MS 2025 — Componente Qualidade eMulti"

    def _params(self):
        ini, fim = self.periodo
        p = {"ini": ini, "fim": fim}
        for i, pref in enumerate(CBO_EMULTI_PREFIXES):
            p[f"cbo{i}"] = f"{pref}%"
        return p

    def _cbo_filter(self) -> str:
        conds = " OR ".join([f"cbo.nu_cbo LIKE %(cbo{i})s" for i in range(len(CBO_EMULTI_PREFIXES))])
        return f"({conds})"

    def _calc(self, sql: str) -> ResultadoIndicador:
        rows = query(sql, self._params())
        row = rows[0] if rows else {"denominador": 0, "numerador": 0}
        return ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(row["numerador"] or 0), denominador=int(row["denominador"] or 0),
            componente=self.componente, bloco=self.bloco, invertido=self.invertido,
            meta=self.meta, nota_tecnica=self.nota_tecnica,
        )


# =============================================================================
# M1 — Média de atendimentos por pessoa assistida pela eMulti
# Denominador: pessoas distintas atendidas pela eMulti no período
# Numerador: total de atendimentos realizados pela eMulti no período
# Valor: numerador / denominador (média, não percentual)
# =============================================================================
class IndicadorM1(_BaseM):
    codigo = "M1"
    nome = "Média de atendimentos por pessoa (eMulti)"
    descricao_numerador = "Total de atendimentos realizados pela eMulti"
    descricao_denominador = "Pessoas distintas atendidas pela eMulti"
    meta = 2.0  # média esperada: 2 atendimentos por pessoa/quadrimestre

    def calcular(self) -> ResultadoIndicador:
        sql = f"""
        SELECT
          COUNT(DISTINCT fai.co_fat_cidadao_pec) AS denominador,
          COUNT(*) AS numerador
        FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
        JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND {self._cbo_filter()}
          AND fai.co_fat_cidadao_pec IS NOT NULL
        """
        r = super()._calc(sql)
        # Sobrescreve o cálculo padrão (que é %) → aqui é média
        r.valor = round(r.numerador / r.denominador, 2) if r.denominador else 0.0
        return r

    def detalhar(self) -> list[dict]:
        sql = f"""
        WITH atend AS (
            SELECT fai.co_fat_cidadao_pec, COUNT(*) AS qt,
                   MAX(t.dt_registro) AS dt_ultima,
                   STRING_AGG(DISTINCT cbo.no_cbo, ', ') AS profissionais
            FROM tb_fat_atendimento_individual fai
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
            JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
            WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
              AND {self._cbo_filter()}
              AND fai.co_fat_cidadao_pec IS NOT NULL
            GROUP BY fai.co_fat_cidadao_pec
        ),
        gp AS (SELECT co_fat_cidadao_pec FROM atend)
        SELECT {PAC_COLS},
          atend.qt AS qt_atendimentos, atend.dt_ultima, atend.profissionais,
          (atend.qt >= 2) AS atingiu,
          ARRAY_REMOVE(ARRAY[
            CASE WHEN atend.qt = 1 THEN 'Apenas 1 atendimento no período' END
          ], NULL) AS pendencias
        FROM gp
        {PAC_JOINS}
        JOIN atend ON atend.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
        ORDER BY atend.qt DESC, c.no_cidadao
        LIMIT 2000
        """
        return query(sql, self._params())


# =============================================================================
# M2 — Ações interprofissionais (atendimento compartilhado)
# Numerador: atendimentos com 2 profissionais (co_dim_profissional_2 preenchido)
# Denominador: total de atendimentos da eMulti
# =============================================================================
class IndicadorM2(_BaseM):
    codigo = "M2"
    nome = "Ações interprofissionais (eMulti)"
    descricao_numerador = "Atendimentos compartilhados (2 profissionais)"
    descricao_denominador = "Total de atendimentos da eMulti"
    meta = 20.0

    def calcular(self) -> ResultadoIndicador:
        sql = f"""
        SELECT
          COUNT(*) AS denominador,
          SUM(CASE WHEN fai.co_dim_profissional_2 IS NOT NULL
                    AND fai.co_dim_profissional_2 > 1
                   THEN 1 ELSE 0 END) AS numerador
        FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
        JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND {self._cbo_filter()}
        """
        return super()._calc(sql)

    def detalhar(self) -> list[dict]:
        sql = f"""
        WITH compart AS (
            SELECT fai.co_fat_cidadao_pec, COUNT(*) AS qt, MAX(t.dt_registro) AS dt_ultima
            FROM tb_fat_atendimento_individual fai
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
            JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
            WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
              AND {self._cbo_filter()}
              AND fai.co_dim_profissional_2 IS NOT NULL
              AND fai.co_dim_profissional_2 > 1
              AND fai.co_fat_cidadao_pec IS NOT NULL
            GROUP BY fai.co_fat_cidadao_pec
        ),
        gp AS (SELECT co_fat_cidadao_pec FROM compart)
        SELECT {PAC_COLS},
          compart.qt AS qt_compartilhados, compart.dt_ultima,
          true AS atingiu,
          ARRAY[compart.qt || ' atendimentos compartilhados'] AS pendencias
        FROM gp
        {PAC_JOINS}
        JOIN compart ON compart.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
        ORDER BY compart.qt DESC, c.no_cidadao
        LIMIT 2000
        """
        return query(sql, self._params())
