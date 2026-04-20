"""Componente Vínculo e Acompanhamento Territorial (CVAT).

Referência: Portaria GM/MS nº 7.639/2025 — SIAPS (sucessor do SISAB).

O CVAT avalia a qualificação do cadastro, a reorganização da APS no território e
o acompanhamento de pessoas.

Indicadores implementados (aproximação):
- V1 Cobertura cadastral — cadastrados vinculados / população estimada
- V2 Acompanhamento ativo — cadastrados com atendimento nos últimos 12 meses
- V3 Atualização cadastral — cadastros atualizados nos últimos 24 meses
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador
from app.config import settings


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


class _BaseVinculo(IndicadorBase):
    componente = "VINCULO"
    bloco = "V"
    nota_tecnica = "Portaria GM/MS 7.639/2025 — SIAPS (CVAT)"

    def _params(self):
        ini, fim = self.periodo
        return {"ini": ini, "fim": fim, "pop": settings.populacao}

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
# V1 — Cobertura cadastral
# Denominador: população estimada (.env POPULACAO)
# Numerador: cadastrados vivos com equipe vinculada
# =============================================================================
class IndicadorV1(_BaseVinculo):
    codigo = "V1"
    nome = "Cobertura cadastral (vinculados à equipe)"
    descricao_numerador = "Pessoas cadastradas vivas vinculadas a equipe"
    descricao_denominador = "População estimada do município"
    meta = 75.0

    def calcular(self) -> ResultadoIndicador:
        return self._calc("""
            SELECT %(pop)s ::int AS denominador,
                   COUNT(*) AS numerador
            FROM tb_fat_cidadao_pec c
            WHERE COALESCE(c.st_deletar, 0) = 0
              AND COALESCE(c.st_faleceu, 0) = 0
              AND c.co_dim_equipe_vinc IS NOT NULL
              AND c.co_dim_equipe_vinc > 1
        """)

    def detalhar(self) -> list[dict]:
        # Mostra distribuição por equipe
        return query("""
            SELECT eq.no_equipe, eq.nu_ine, COUNT(*) AS qt_cidadaos
            FROM tb_fat_cidadao_pec c
            LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
            WHERE COALESCE(c.st_deletar, 0) = 0
              AND COALESCE(c.st_faleceu, 0) = 0
            GROUP BY eq.no_equipe, eq.nu_ine
            ORDER BY qt_cidadaos DESC
        """)


# =============================================================================
# V2 — Acompanhamento ativo
# Denominador: cadastrados vinculados a equipe
# Numerador: dessas pessoas, com pelo menos 1 atendimento em 12 meses
# =============================================================================
class IndicadorV2(_BaseVinculo):
    codigo = "V2"
    nome = "Acompanhamento ativo (últimos 12 meses)"
    descricao_numerador = "Cadastrados com atendimento em 12 meses"
    descricao_denominador = "Cadastrados vivos vinculados a equipe"
    meta = 50.0

    def calcular(self) -> ResultadoIndicador:
        return self._calc("""
            WITH elegiveis AS (
                SELECT co_seq_fat_cidadao_pec AS id FROM tb_fat_cidadao_pec
                WHERE COALESCE(st_deletar, 0) = 0 AND COALESCE(st_faleceu, 0) = 0
                  AND co_dim_equipe_vinc IS NOT NULL AND co_dim_equipe_vinc > 1
            ),
            ativos AS (
                SELECT DISTINCT fai.co_fat_cidadao_pec
                FROM tb_fat_atendimento_individual fai
                JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
                WHERE t.dt_registro >= (%(fim)s ::date - INTERVAL '12 months')::date
            )
            SELECT COUNT(*) AS denominador,
                   SUM(CASE WHEN id IN (SELECT co_fat_cidadao_pec FROM ativos) THEN 1 ELSE 0 END) AS numerador
            FROM elegiveis
        """)

    def detalhar(self) -> list[dict]:
        sql = f"""
        WITH elegiveis AS (
            SELECT co_seq_fat_cidadao_pec AS co_fat_cidadao_pec FROM tb_fat_cidadao_pec
            WHERE COALESCE(st_deletar, 0) = 0 AND COALESCE(st_faleceu, 0) = 0
              AND co_dim_equipe_vinc IS NOT NULL AND co_dim_equipe_vinc > 1
        ),
        ultimo AS (
            SELECT fai.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima
            FROM tb_fat_atendimento_individual fai
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
            GROUP BY fai.co_fat_cidadao_pec
        ),
        gp AS (SELECT * FROM elegiveis)
        SELECT {PAC_COLS},
          u.dt_ultima,
          (u.dt_ultima >= (%(fim)s ::date - INTERVAL '12 months')::date) AS atingiu,
          ARRAY_REMOVE(ARRAY[
            CASE WHEN u.dt_ultima IS NULL THEN 'Nunca teve atendimento' END,
            CASE WHEN u.dt_ultima IS NOT NULL AND u.dt_ultima < (%(fim)s ::date - INTERVAL '12 months')::date
                 THEN 'Sem atendimento desde ' || to_char(u.dt_ultima, 'DD/MM/YYYY') END
          ], NULL) AS pendencias
        FROM gp
        {PAC_JOINS}
        LEFT JOIN ultimo u ON u.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
        ORDER BY atingiu DESC NULLS LAST, c.no_cidadao
        LIMIT 3000
        """
        return query(sql, self._params())


# =============================================================================
# V3 — Atualização cadastral (últimos 24 meses)
# Denominador: cadastrados vivos
# Numerador: com ficha de cadastro individual atualizada nos últimos 24 meses
# =============================================================================
class IndicadorV3(_BaseVinculo):
    codigo = "V3"
    nome = "Cadastro atualizado (últimos 24 meses)"
    descricao_numerador = "Pessoas com FCI atualizada em 24 meses"
    descricao_denominador = "Cadastrados vivos"
    meta = 80.0

    def calcular(self) -> ResultadoIndicador:
        return self._calc("""
            WITH elegiveis AS (
                SELECT co_seq_fat_cidadao_pec AS id FROM tb_fat_cidadao_pec
                WHERE COALESCE(st_deletar, 0) = 0 AND COALESCE(st_faleceu, 0) = 0
            ),
            atualizado AS (
                SELECT DISTINCT fci.co_fat_cidadao_pec
                FROM tb_fat_cad_individual fci
                JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fci.co_dim_tempo
                WHERE t.dt_registro >= (%(fim)s ::date - INTERVAL '24 months')::date
            )
            SELECT COUNT(*) AS denominador,
                   SUM(CASE WHEN id IN (SELECT co_fat_cidadao_pec FROM atualizado) THEN 1 ELSE 0 END) AS numerador
            FROM elegiveis
        """)

    def detalhar(self) -> list[dict]:
        sql = f"""
        WITH elegiveis AS (
            SELECT co_seq_fat_cidadao_pec AS co_fat_cidadao_pec FROM tb_fat_cidadao_pec
            WHERE COALESCE(st_deletar, 0) = 0 AND COALESCE(st_faleceu, 0) = 0
        ),
        fci AS (
            SELECT fci.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_atualizacao
            FROM tb_fat_cad_individual fci
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fci.co_dim_tempo
            GROUP BY fci.co_fat_cidadao_pec
        ),
        gp AS (SELECT * FROM elegiveis)
        SELECT {PAC_COLS},
          fci.dt_atualizacao,
          (fci.dt_atualizacao >= (%(fim)s ::date - INTERVAL '24 months')::date) AS atingiu,
          ARRAY_REMOVE(ARRAY[
            CASE WHEN fci.dt_atualizacao IS NULL THEN 'Sem ficha de cadastro individual' END,
            CASE WHEN fci.dt_atualizacao IS NOT NULL
                  AND fci.dt_atualizacao < (%(fim)s ::date - INTERVAL '24 months')::date
                 THEN 'FCI desatualizada desde ' || to_char(fci.dt_atualizacao, 'DD/MM/YYYY') END
          ], NULL) AS pendencias
        FROM gp
        {PAC_JOINS}
        LEFT JOIN fci ON fci.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
        ORDER BY atingiu DESC NULLS LAST, c.no_cidadao
        LIMIT 3000
        """
        return query(sql, self._params())
