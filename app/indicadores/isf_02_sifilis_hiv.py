"""ISF-2  Sífilis e HIV em gestantes."""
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
           COALESCE(g.st_solicitacao_vdrl, 0) = 1                                 AS vdrl_solicitado,
           COALESCE(g.st_avaliacao_vdrl, 0)   = 1                                 AS vdrl_avaliado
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
),
exames_hiv AS (
    SELECT DISTINCT pr.co_fat_cidadao_pec
    FROM tb_fat_atd_ind_procedimentos pr
    LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
    JOIN gp ON gp.co_fat_cidadao_pec = pr.co_fat_cidadao_pec
    WHERE t.dt_registro BETWEEN gp.dt_inicio AND LEAST(gp.dt_fim, %(fim)s ::date)
      AND (UPPER(COALESCE(pa.ds_proced,'')) LIKE %(k_hiv)s OR UPPER(COALESCE(ps.ds_proced,'')) LIKE %(k_hiv)s)
      -- Exclui testes de carga viral (monitoramento de HIV+, não triagem)
      AND UPPER(COALESCE(pa.ds_proced,'')) NOT LIKE '%%CARGA VIRAL%%'
      AND UPPER(COALESCE(ps.ds_proced,'')) NOT LIKE '%%CARGA VIRAL%%'
      AND UPPER(COALESCE(pa.ds_proced,'')) NOT LIKE '%%RT-PCR%%'
      AND UPPER(COALESCE(ps.ds_proced,'')) NOT LIKE '%%RT-PCR%%'
)
SELECT
    COUNT(*) AS denominador,
    SUM(CASE WHEN gp.vdrl_solicitado AND gp.co_fat_cidadao_pec IN (SELECT co_fat_cidadao_pec FROM exames_hiv)
             THEN 1 ELSE 0 END) AS numerador
FROM gp;
"""

SQL_DETALHE = """
WITH gp AS (
    SELECT DISTINCT ON (g.co_fat_cidadao_pec)
           g.co_fat_cidadao_pec,
           g.dt_inicio_gestacao                                                     AS dt_inicio,
           COALESCE(g.dt_inicio_puerperio, %(fim)s ::date + INTERVAL '300 days')::date AS dt_fim,
           COALESCE(g.st_solicitacao_vdrl, 0) = 1                                 AS vdrl_solicitado,
           COALESCE(g.st_avaliacao_vdrl, 0)   = 1                                 AS vdrl_avaliado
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
),
hiv AS (
    SELECT pr.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_hiv
    FROM tb_fat_atd_ind_procedimentos pr
    LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
    JOIN gp ON gp.co_fat_cidadao_pec = pr.co_fat_cidadao_pec
    WHERE t.dt_registro BETWEEN gp.dt_inicio AND LEAST(gp.dt_fim, %(fim)s ::date)
      AND (UPPER(COALESCE(pa.ds_proced,'')) LIKE %(k_hiv)s OR UPPER(COALESCE(ps.ds_proced,'')) LIKE %(k_hiv)s)
      -- Exclui testes de carga viral (monitoramento de HIV+, não triagem)
      AND UPPER(COALESCE(pa.ds_proced,'')) NOT LIKE '%%CARGA VIRAL%%'
      AND UPPER(COALESCE(ps.ds_proced,'')) NOT LIKE '%%CARGA VIRAL%%'
      AND UPPER(COALESCE(pa.ds_proced,'')) NOT LIKE '%%RT-PCR%%'
      AND UPPER(COALESCE(ps.ds_proced,'')) NOT LIKE '%%RT-PCR%%'
    GROUP BY pr.co_fat_cidadao_pec
)
SELECT
    gp.co_fat_cidadao_pec AS id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    gp.dt_inicio AS dt_inicio_gestacao,
    gp.vdrl_solicitado, gp.vdrl_avaliado,
    (hiv.co_fat_cidadao_pec IS NOT NULL) AS hiv_solicitado,
    hiv.dt_hiv AS dt_hiv_solicitado,
    (gp.vdrl_solicitado AND hiv.co_fat_cidadao_pec IS NOT NULL) AS atingiu,
    ARRAY_REMOVE(ARRAY[
        CASE WHEN NOT gp.vdrl_solicitado THEN 'VDRL (sífilis) pendente' END,
        CASE WHEN hiv.co_fat_cidadao_pec IS NULL THEN 'Teste HIV pendente' END,
        CASE WHEN gp.vdrl_solicitado AND NOT gp.vdrl_avaliado THEN 'VDRL solicitado mas não avaliado' END
    ], NULL) AS pendencias
FROM gp
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = gp.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
LEFT JOIN hiv ON hiv.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
ORDER BY atingiu DESC, c.no_cidadao
"""


class IndicadorISF02(IndicadorBase):
    codigo = "ISF-02"
    componente = 'ISF'
    bloco = 'ISF'
    nome = "Gestantes com sorologia de sífilis e HIV"
    descricao_numerador = "Gestantes com VDRL solicitado E teste de HIV solicitado/realizado"
    descricao_denominador = "Gestantes identificadas pela APS no quadrimestre"
    meta = 60.0

    def _params(self):
        ini, fim = self.periodo
        return {"ini": ini, "fim": fim, "k_hiv": "%HIV%"}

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
