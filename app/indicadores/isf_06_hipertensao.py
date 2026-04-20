"""ISF-6  Hipertensos com consulta e PA aferida no semestre (NT 18/2022-SAPS/MS).

Regra oficial:
- Denominador: hipertensos identificados pela APS (autorreferidos/diagnosticados),
  vinculados à equipe, vivos, com cadastro ativo.
- Numerador: hipertensos com consulta individual + aferição de PA nos últimos
  6 meses (semestre anterior ao fim do quadrimestre).
- Meta oficial: 50%.

Fonte: view oficial `lista_nominal_hipertensos` do e-SUS APS (mesma fonte do
SISAB/SIAPS). A view já calcula `realizou_afericao_ultimos_6_meses` seguindo
a regra do Previne Brasil.
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


SQL_RESUMO = """
SELECT
    COUNT(*) AS denominador,
    SUM(CASE WHEN realizou_consulta_ultimos_6_meses
                  AND realizou_afericao_ultimos_6_meses
             THEN 1 ELSE 0 END) AS numerador
FROM lista_nominal_hipertensos
WHERE COALESCE(se_faleceu, 0) = 0
  AND COALESCE(se_mudou, 0) = 0
"""

SQL_DETALHE = """
SELECT
    co_seq_fat_cidadao_pec AS id,
    cidadao_nome AS no_cidadao,
    cidadao_cns AS nu_cns,
    cidadao_cpf AS nu_cpf,
    COALESCE(cidadao_celular, cidadao_telefone) AS telefone,
    dt_nascimento,
    equipe_nome_cadastro AS no_equipe,
    equipe_ine_cadastro AS nu_ine,
    estabelecimento_nome_cadastro AS no_unidade_saude,
    estabelecimento_cnes_cadastro AS nu_cnes,
    dt_consulta_mais_recente AS dt_ultima_consulta,
    dt_afericao_pressao_mais_recente AS dt_ultima_pa,
    realizou_consulta_ultimos_6_meses AS consulta_6m_ok,
    realizou_afericao_ultimos_6_meses AS pa_6m_ok,
    (realizou_consulta_ultimos_6_meses AND realizou_afericao_ultimos_6_meses) AS atingiu,
    ARRAY_REMOVE(ARRAY[
        CASE WHEN NOT COALESCE(realizou_consulta_ultimos_6_meses, FALSE)
             THEN CASE WHEN dt_consulta_mais_recente IS NULL
                       THEN 'Nunca teve consulta registrada'
                       ELSE 'Última consulta em ' || to_char(dt_consulta_mais_recente, 'DD/MM/YYYY')
                            || ' (há mais de 6 meses — precisa nova consulta até 30/04)' END END,
        CASE WHEN NOT COALESCE(realizou_afericao_ultimos_6_meses, FALSE)
             THEN CASE WHEN dt_afericao_pressao_mais_recente IS NULL
                       THEN 'Nunca teve PA aferida'
                       ELSE 'Última PA aferida em ' || to_char(dt_afericao_pressao_mais_recente, 'DD/MM/YYYY')
                            || ' (há mais de 6 meses — precisa aferir PA até 30/04)' END END
    ], NULL) AS pendencias
FROM lista_nominal_hipertensos
WHERE COALESCE(se_faleceu, 0) = 0
  AND COALESCE(se_mudou, 0) = 0
ORDER BY atingiu DESC NULLS LAST, cidadao_nome
"""


class IndicadorISF06(IndicadorBase):
    codigo = "ISF-06"
    componente = 'ISF'
    bloco = 'ISF'
    nome = "Hipertensos com PA aferida (últimos 6 meses)"
    descricao_numerador = "Hipertensos com consulta + PA aferida nos últimos 6 meses"
    descricao_denominador = "Hipertensos identificados pela APS"
    meta = 50.0
    nota_tecnica = "NT 18/2022 SAPS/MS — view oficial lista_nominal_hipertensos"

    def _params(self):
        ini, fim = self.periodo
        return {"ini": ini, "fim": fim}

    def calcular(self) -> ResultadoIndicador:
        rows = query(SQL_RESUMO, {})
        row = rows[0] if rows else {"denominador": 0, "numerador": 0}
        return ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(row["numerador"] or 0), denominador=int(row["denominador"] or 0),
            componente=self.componente, bloco=self.bloco, invertido=self.invertido,
            meta=self.meta, nota_tecnica=self.nota_tecnica,
        )

    def detalhar(self) -> list[dict]:
        return query(SQL_DETALHE, {})
