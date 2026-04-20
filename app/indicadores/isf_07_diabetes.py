"""ISF-7  Diabéticos com HbA1c solicitada.

Regra oficial (NT 19/2022-SAPS/MS):
  Proporção de pessoas com DM com consulta e solicitação de hemoglobina glicada
  no SEMESTRE (6 meses anteriores ao fim do quadrimestre avaliado).

Fontes de HbA1c consideradas:
  1. tb_fat_atd_ind_exames (solicitação/realização)
  2. tb_fat_atd_ind_procedimentos (procedimento realizado)

Sinônimos do exame: GLICAD, HBA1C, GLICOSIL, HEMOGLOBINA GLIC.
"""
from __future__ import annotations

from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


_CTE_HBA1C = """
WITH hba1c_ex AS (
    SELECT e.co_fat_cidadao_pec,
           COALESCE(e.dt_realizacao, e.dt_solicitacao) AS dt_exame
    FROM tb_fat_atd_ind_exames e
    JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = e.co_dim_procedimento
    WHERE UPPER(p.ds_proced) LIKE '%%GLICAD%%'
       OR UPPER(p.ds_proced) LIKE '%%HBA1C%%'
       OR UPPER(p.ds_proced) LIKE '%%GLICOSIL%%'
       OR UPPER(p.ds_proced) LIKE '%%HEMOGLOBINA GLIC%%'
),
hba1c_pr AS (
    -- Busca em AMBOS os campos (avaliado OU solicitado) — o Previne conta a
    -- SOLICITAÇÃO, que fica em co_dim_procedimento_solicitado quando o médico
    -- pede o exame durante o atendimento.
    SELECT pr.co_fat_cidadao_pec, t.dt_registro AS dt_exame
    FROM tb_fat_atd_ind_procedimentos pr
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
    LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
    LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
    WHERE
         UPPER(COALESCE(pa.ds_proced, '')) LIKE '%%GLICAD%%'
      OR UPPER(COALESCE(pa.ds_proced, '')) LIKE '%%HBA1C%%'
      OR UPPER(COALESCE(pa.ds_proced, '')) LIKE '%%GLICOSIL%%'
      OR UPPER(COALESCE(pa.ds_proced, '')) LIKE '%%HEMOGLOBINA GLIC%%'
      OR UPPER(COALESCE(ps.ds_proced, '')) LIKE '%%GLICAD%%'
      OR UPPER(COALESCE(ps.ds_proced, '')) LIKE '%%HBA1C%%'
      OR UPPER(COALESCE(ps.ds_proced, '')) LIKE '%%GLICOSIL%%'
      OR UPPER(COALESCE(ps.ds_proced, '')) LIKE '%%HEMOGLOBINA GLIC%%'
),
hba1c AS (
    SELECT co_fat_cidadao_pec, MAX(dt_exame) AS dt_exame FROM (
        SELECT * FROM hba1c_ex UNION ALL SELECT * FROM hba1c_pr
    ) u
    WHERE dt_exame IS NOT NULL
    GROUP BY co_fat_cidadao_pec
)
"""

# Janela: últimos 6 meses (semestre) — NT 19/2022-SAPS/MS
_JANELA = "(%(fim)s ::date - INTERVAL '6 months')::date"


SQL_RESUMO = f"""
{_CTE_HBA1C},
diabeticos AS (
    SELECT DISTINCT r.co_fat_cidadao_pec
    FROM tb_fat_rel_op_risco_cardio r
    JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = r.co_fat_cidadao_pec
    WHERE (r.dt_diabetes_fci_sim IS NOT NULL OR r.dt_diabetes_fai IS NOT NULL)
      AND COALESCE(c.st_faleceu, 0) = 0 AND c.co_dim_equipe_vinc > 1
)
SELECT
    COUNT(*) AS denominador,
    SUM(CASE WHEN h.dt_exame >= {_JANELA} AND h.dt_exame <= %(fim)s ::date
             THEN 1 ELSE 0 END) AS numerador
FROM diabeticos d
LEFT JOIN hba1c h ON h.co_fat_cidadao_pec = d.co_fat_cidadao_pec
"""


SQL_DETALHE = f"""
{_CTE_HBA1C},
diabeticos AS (
    SELECT DISTINCT r.co_fat_cidadao_pec AS id
    FROM tb_fat_rel_op_risco_cardio r
    JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = r.co_fat_cidadao_pec
    WHERE (r.dt_diabetes_fci_sim IS NOT NULL OR r.dt_diabetes_fai IS NOT NULL)
      AND COALESCE(c.st_faleceu, 0) = 0 AND c.co_dim_equipe_vinc > 1
)
SELECT
    d.id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    h.dt_exame,
    (h.dt_exame >= {_JANELA} AND h.dt_exame <= %(fim)s ::date) AS atingiu,
    ARRAY_REMOVE(ARRAY[
        CASE WHEN h.dt_exame IS NULL THEN 'Nunca teve HbA1c registrada' END,
        CASE WHEN h.dt_exame IS NOT NULL
              AND h.dt_exame < {_JANELA}
             THEN 'Última HbA1c em ' || to_char(h.dt_exame, 'DD/MM/YYYY')
                  || ' (' || ((%(fim)s ::date - h.dt_exame) / 30) || ' meses atrás · fora do semestre)' END
    ], NULL) AS pendencias
FROM diabeticos d
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = d.id
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
LEFT JOIN hba1c h ON h.co_fat_cidadao_pec = d.id
ORDER BY atingiu DESC NULLS LAST, c.no_cidadao
"""


class IndicadorISF07(IndicadorBase):
    codigo = "ISF-07"
    componente = 'ISF'
    bloco = 'ISF'
    nome = "Diabéticos com HbA1c solicitada"
    descricao_numerador = "Diabéticos com HbA1c solicitada no semestre (últimos 6 meses)"
    descricao_denominador = "Diabéticos identificados pela APS"
    meta = 50.0
    nota_tecnica = "NT 19/2022 SAPS/MS — Previne Brasil"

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
            meta=self.meta, nota_tecnica=self.nota_tecnica,
        )

    def detalhar(self) -> list[dict]:
        return query(SQL_DETALHE, self._params())
