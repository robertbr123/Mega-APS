"""ISF-5  Coleta de citopatológico em mulheres 25-64 anos.

Fonte dos dados: view oficial `lista_nominal_citopatologico` do e-SUS APS.
Essa view é gerada pelo próprio PEC e segue a regra do SISAB/Previne Brasil
(NT 14/2022-SAPS/MS): mulheres 25-64a com `realizou_exame_ultimos_36_meses`.
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


SQL_RESUMO = """
SELECT
    COUNT(*) AS denominador,
    SUM(CASE WHEN realizou_exame_ultimos_36_meses THEN 1 ELSE 0 END) AS numerador
FROM lista_nominal_citopatologico
WHERE paciente_idade_atual BETWEEN 25 AND 64
"""

SQL_DETALHE = """
SELECT
    chave_mulher AS id,
    paciente_nome AS no_cidadao,
    cidadao_cns AS nu_cns,
    cidadao_cpf AS nu_cpf,
    COALESCE(cidadao_celular, cidadao_telefone) AS telefone,
    dt_nascimento,
    paciente_idade_atual AS idade,
    equipe_nome_cadastro AS no_equipe,
    equipe_ine_cadastro AS nu_ine,
    estabelecimento_nome_cadastro AS no_unidade_saude,
    estabelecimento_cnes_cadastro AS nu_cnes,
    dt_ultimo_exame AS ultima_coleta,
    data_projetada_proximo_exame AS proximo_previsto,
    data_limite_a_realizar_proximo_exame AS prazo_limite,
    status_exame,
    realizou_exame_ultimos_36_meses AS atingiu,
    ARRAY_REMOVE(ARRAY[
        CASE WHEN dt_ultimo_exame IS NULL THEN 'Nunca realizou citopatológico' END,
        CASE WHEN dt_ultimo_exame IS NOT NULL AND NOT realizou_exame_ultimos_36_meses
             THEN 'Última coleta em ' || to_char(dt_ultimo_exame, 'DD/MM/YYYY') || ' (há mais de 3 anos)' END,
        CASE WHEN data_limite_a_realizar_proximo_exame IS NOT NULL
              AND data_limite_a_realizar_proximo_exame < CURRENT_DATE
              AND NOT realizou_exame_ultimos_36_meses
             THEN 'Prazo vencido em ' || to_char(data_limite_a_realizar_proximo_exame, 'DD/MM/YYYY') END
    ], NULL) AS pendencias
FROM lista_nominal_citopatologico
WHERE paciente_idade_atual BETWEEN 25 AND 64
ORDER BY atingiu DESC NULLS LAST, paciente_nome
"""


class IndicadorISF05(IndicadorBase):
    codigo = "ISF-05"
    componente = 'ISF'
    bloco = 'ISF'
    nome = "Citopatológico do colo do útero"
    descricao_numerador = "Mulheres 25-64 com coleta nos últimos 3 anos"
    descricao_denominador = "Mulheres 25-64 anos cadastradas"
    meta = 40.0
    nota_tecnica = "NT 14/2022 SAPS/MS — view oficial lista_nominal_citopatologico"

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
