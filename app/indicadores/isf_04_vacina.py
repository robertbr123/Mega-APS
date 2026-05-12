"""ISF-4  Cobertura vacinal de Poliomielite inativada e Pentavalente (3ª dose).

Regra oficial (NT 17/2022-SAPS/MS):
- Denominador: crianças com 12 a 23 meses residentes no município,
  cadastradas/vinculadas à APS.
- Numerador: crianças que receberam 3ª dose de Pentavalente (id=42) E
  3ª dose de Poliomielite inativada (id=22) ou oral (id=28).
- Meta oficial: ≥ 95%.

O campo `ds_filtro_imunobiologico` em tb_fat_vacinacao usa o identificador
do imunobiológico entre barras: |42| penta, |43| hexa, |22| polio inj, |28| polio oral.
Idem para `ds_filtro_dose_imunobiologico`: |3| = 3ª dose (ou |4|, |5| para reforços).
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


_ELEGIVEIS = """
elegiveis AS (
    SELECT c.co_seq_fat_cidadao_pec AS id, t.dt_registro AS dt_nascimento
    FROM tb_fat_cidadao_pec c
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
    WHERE COALESCE(c.st_faleceu, 0) = 0
      AND COALESCE(c.st_deletar, 0) = 0
      AND c.co_dim_equipe_vinc > 1
      AND t.dt_registro BETWEEN (%(fim)s ::date - INTERVAL '23 months')::date
                            AND (%(fim)s ::date - INTERVAL '12 months')::date
)
"""

_VACINADAS = """
penta3 AS (
    SELECT DISTINCT v.co_fat_cidadao_pec FROM tb_fat_vacinacao v
    WHERE (v.ds_filtro_imunobiologico LIKE '%%|42|%%'
        OR v.ds_filtro_imunobiologico LIKE '%%|43|%%')
      AND (v.ds_filtro_dose_imunobiologico LIKE '%%|3|%%'
        OR v.ds_filtro_dose_imunobiologico LIKE '%%|4|%%'
        OR v.ds_filtro_dose_imunobiologico LIKE '%%|5|%%')
      AND v.dt_inicial_atendimento::date <= %(fim)s ::date
),
polio3 AS (
    SELECT DISTINCT v.co_fat_cidadao_pec FROM tb_fat_vacinacao v
    WHERE (v.ds_filtro_imunobiologico LIKE '%%|22|%%'
        OR v.ds_filtro_imunobiologico LIKE '%%|28|%%')
      AND (v.ds_filtro_dose_imunobiologico LIKE '%%|3|%%'
        OR v.ds_filtro_dose_imunobiologico LIKE '%%|4|%%'
        OR v.ds_filtro_dose_imunobiologico LIKE '%%|5|%%')
      AND v.dt_inicial_atendimento::date <= %(fim)s ::date
)
"""

SQL_RESUMO = f"""
WITH {_ELEGIVEIS},
{_VACINADAS}
SELECT
    COUNT(*) AS denominador,
    SUM(CASE WHEN e.id IN (SELECT co_fat_cidadao_pec FROM penta3)
              AND e.id IN (SELECT co_fat_cidadao_pec FROM polio3)
             THEN 1 ELSE 0 END) AS numerador
FROM elegiveis e
"""

SQL_DETALHE = f"""
WITH {_ELEGIVEIS},
{_VACINADAS}
SELECT
    el.id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    el.dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    (el.id IN (SELECT co_fat_cidadao_pec FROM penta3)) AS penta_ok,
    (el.id IN (SELECT co_fat_cidadao_pec FROM polio3)) AS polio_ok,
    (el.id IN (SELECT co_fat_cidadao_pec FROM penta3)
     AND el.id IN (SELECT co_fat_cidadao_pec FROM polio3)) AS atingiu,
    ARRAY_REMOVE(ARRAY[
        CASE WHEN el.id NOT IN (SELECT co_fat_cidadao_pec FROM penta3) THEN '3ª dose Pentavalente pendente' END,
        CASE WHEN el.id NOT IN (SELECT co_fat_cidadao_pec FROM polio3) THEN '3ª dose Poliomielite pendente' END
    ], NULL) AS pendencias
FROM elegiveis el
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = el.id
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
ORDER BY atingiu DESC, c.no_cidadao
"""


class IndicadorISF04(IndicadorBase):
    codigo = "ISF-04"
    componente = 'ISF'
    bloco = 'ISF'
    nome = "Cobertura vacinal Polio + Pentavalente (12-23m)"
    descricao_numerador = "Crianças 12-23m com 3ª dose Penta + 3ª dose Pólio"
    descricao_denominador = "Crianças 12-23m vinculadas à APS"
    meta = 95.0
    nota_tecnica = "NT 17/2022 SAPS/MS — Previne Brasil"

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
