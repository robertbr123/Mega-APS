"""ISF-3  Saúde bucal em gestantes."""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador

SQL_RESUMO = """
WITH gp AS (
    -- DISTINCT ON: uma linha por mulher (gestação mais recente com puerpério no Q)
    SELECT DISTINCT ON (g.co_fat_cidadao_pec)
           g.co_fat_cidadao_pec,
           g.dt_inicio_gestacao                                                     AS dt_inicio,
           COALESCE(g.dt_inicio_puerperio, %(fim)s ::date + INTERVAL '300 days')::date AS dt_fim,
           g.dt_fao_ultimo
    FROM tb_fat_rel_op_gestante g
    JOIN tb_fat_cidadao_pec cp ON cp.co_seq_fat_cidadao_pec = g.co_fat_cidadao_pec
    WHERE g.dt_inicio_puerperio BETWEEN %(ini)s ::date AND %(fim)s ::date
      AND COALESCE(cp.st_faleceu, 0) = 0 AND cp.co_dim_equipe_vinc > 1
      AND EXISTS (SELECT 1 FROM tb_fat_atendimento_individual fai
                  JOIN tb_dim_tempo tt ON tt.co_seq_dim_tempo = fai.co_dim_tempo
                  WHERE fai.co_fat_cidadao_pec = g.co_fat_cidadao_pec
                    AND tt.dt_registro >= g.dt_inicio_gestacao
                    AND fai.nu_idade_gestacional_semanas IS NOT NULL)
    ORDER BY g.co_fat_cidadao_pec, g.dt_inicio_puerperio DESC, g.dt_inicio_gestacao DESC
)
SELECT
    COUNT(*) AS denominador,
    SUM(CASE WHEN gp.dt_fao_ultimo BETWEEN gp.dt_inicio AND LEAST(gp.dt_fim, %(fim)s ::date)
             THEN 1 ELSE 0 END) AS numerador
FROM gp;
"""

SQL_DETALHE = """
WITH gp AS (
    SELECT DISTINCT ON (g.co_fat_cidadao_pec)
           g.co_fat_cidadao_pec,
           g.dt_inicio_gestacao                                                     AS dt_inicio,
           COALESCE(g.dt_inicio_puerperio, %(fim)s ::date + INTERVAL '300 days')::date AS dt_fim,
           g.dt_fao_ultimo
    FROM tb_fat_rel_op_gestante g
    JOIN tb_fat_cidadao_pec cp ON cp.co_seq_fat_cidadao_pec = g.co_fat_cidadao_pec
    WHERE g.dt_inicio_puerperio BETWEEN %(ini)s ::date AND %(fim)s ::date
      AND COALESCE(cp.st_faleceu, 0) = 0 AND cp.co_dim_equipe_vinc > 1
      AND EXISTS (SELECT 1 FROM tb_fat_atendimento_individual fai
                  JOIN tb_dim_tempo tt ON tt.co_seq_dim_tempo = fai.co_dim_tempo
                  WHERE fai.co_fat_cidadao_pec = g.co_fat_cidadao_pec
                    AND tt.dt_registro >= g.dt_inicio_gestacao
                    AND fai.nu_idade_gestacional_semanas IS NOT NULL)
    ORDER BY g.co_fat_cidadao_pec, g.dt_inicio_puerperio DESC, g.dt_inicio_gestacao DESC
)
SELECT
    gp.co_fat_cidadao_pec AS id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    gp.dt_inicio AS dt_inicio_gestacao,
    gp.dt_fao_ultimo,
    (gp.dt_fao_ultimo BETWEEN gp.dt_inicio AND LEAST(gp.dt_fim, %(fim)s ::date)) AS atingiu,
    ARRAY_REMOVE(ARRAY[
        CASE WHEN gp.dt_fao_ultimo IS NULL THEN 'Nunca teve atendimento odontológico registrado' END,
        CASE WHEN gp.dt_fao_ultimo IS NOT NULL AND gp.dt_fao_ultimo < gp.dt_inicio
             THEN 'Última odontologia em ' || to_char(gp.dt_fao_ultimo, 'DD/MM/YYYY') || ' (antes da gestação)' END
    ], NULL) AS pendencias
FROM gp
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = gp.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
ORDER BY atingiu DESC NULLS LAST, c.no_cidadao
"""


class IndicadorISF03(IndicadorBase):
    codigo = "ISF-03"
    componente = 'ISF'
    bloco = 'ISF'
    nome = "Saúde bucal da gestante"
    descricao_numerador = "Gestantes com pelo menos 1 atendimento odontológico na gestação"
    descricao_denominador = "Gestantes identificadas pela APS no quadrimestre"
    meta = 60.0

    def _params(self):
        ini, fim = self.periodo
        return {"ini": ini, "fim": fim}

    def calcular(self) -> ResultadoIndicador:
        rows = query(SQL_RESUMO, self._params())
        row = rows[0] if rows else {"denominador": 0, "numerador": 0}
        return ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(row["numerador"] or 0), denominador=int(row["denominador"] or 0),
            componente=self.componente, bloco=self.bloco, invertido=self.invertido,
            meta=self.meta,
        )

    def detalhar(self) -> list[dict]:
        return query(SQL_DETALHE, self._params())
