"""Componente II — Vínculo e Acompanhamento Territorial (CVAT).

Metodologia OFICIAL: Nota Metodológica DESCO/SAPS/MS (Portaria SAPS/MS 161/2024,
Portaria GM/MS 3.493/2024). Escores e parâmetros centralizados em `cvat_config`.

Estrutura:  Escore Final = Escore Cadastro (X, 0,75–3,0) + Escore Acompanhamento
(Y, 1,75–7,0) [+ bônus satisfação].  Classificação final via cvat_config.

------------------------------------------------------------------------------
APROXIMAÇÕES (o banco PEC local não expõe tudo que o SIAPS usa — este cálculo é
uma PREVISÃO/monitor, não o valor oficial). Cada uma marcada com [APROX-n]:

  [APROX-1] BPC: não há fonte no PEC. Vulnerabilidade usa só Bolsa Família (PBF).
  [APROX-2] Tipo de equipe (eSF/eAP, 30h/20h) e porte não estão no star-schema.
            A população-parâmetro usa settings.populacao (município). Ver
            cvat_config.POP_PARAMETRO para refinar por equipe no futuro.
  [APROX-3] Elo MICI↔MICDT por cidadão não existe direto nas tabelas fato.
            Aplica-se o fator 0,75 (só cadastro individual) a todos; o fator 1,5
            (individual+domiciliar) fica como refinamento futuro.
  [APROX-4] Satisfação "Meu SUS Digital" é dado externo ao PEC → bônus = 0.

Mapeamento das dimensões nos códigos existentes:
  V1 = Dimensão Cadastro (escore X)
  V2 = Dimensão Acompanhamento (escore Y)
  V3 = Atualização cadastral 24m (auxiliar/diagnóstico — insumo do Cadastro)
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador
from app.indicadores import cvat_config as cv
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

# EXISTS de Bolsa Família (junção por CPF/CNS, padrão de relatorios/bolsa_familia.py)
_PBF_EXISTS = """
EXISTS (
    SELECT 1 FROM tb_cidadao_bolsa_familia bf
    WHERE (bf.tp_documento = 'CPF' AND bf.nu_documento = c.nu_cpf_cidadao)
       OR (bf.tp_documento = 'CNS' AND bf.nu_documento = TRIM(c.nu_cns))
)
"""


class _BaseVinculo(IndicadorBase):
    componente = "VINCULO"
    bloco = "V"
    nota_tecnica = "NM CVAT — Portaria SAPS/MS 161/2024 (cálculo local aproximado)"

    def _params(self):
        ini, fim = self.periodo
        return {"ini": ini, "fim": fim, "pop": self._pop_parametro()}

    def _pop_parametro(self) -> int:
        # [APROX-2] usa a população do município. Sem tipo de equipe/porte no
        # star-schema, não dá para aplicar POP_PARAMETRO por equipe aqui.
        # Fonte de verdade: config_store (gravado pelo admin no cadastro inicial,
        # rota PUT /config); só cai para settings.populacao se não houver override.
        # A auto-descoberta em config.py não funciona neste banco (não há
        # tb_municipio), então settings.populacao costuma vir 0 — por isso o
        # config_store precisa ter prioridade, ou o CVAT zeraria silenciosamente.
        try:
            from app import config_store
            pop = config_store.get("municipio.populacao", None)
            if pop:
                return int(pop)
        except Exception:
            pass
        return int(getattr(settings, "populacao", 0) or 0)

    def _resultado(self, indice: float, pontos: float, tabela) -> ResultadoIndicador:
        """Monta o ResultadoIndicador e injeta escore/conceito do CVAT."""
        pop = self._pop_parametro()
        r = ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(round(pontos)), denominador=pop,
            componente=self.componente, bloco=self.bloco,
            meta=self.meta, nota_tecnica=self.nota_tecnica,
        )
        # valor recalculado pelo base = 100*pontos/pop ≈ índice. Fixa o conceito/escore
        # a partir da faixa oficial da dimensão (não do faixas.py de Qualidade).
        escore, conceito = cv.escore_por_faixa(r.valor, tabela)
        r.escore = escore
        r.conceito = conceito
        r.conceito_label = cv.CONCEITO_LABEL.get(conceito, "")
        r.conceito_valor = cv.CONCEITO_VALOR.get(conceito, 0.0)
        return r


# =============================================================================
# V1 — Dimensão Cadastro (escore X, 0,75–3,0)
#   índice = [ Σ(cadastro individual atualizado 24m) × 0,75 ] / pop_parâmetro × 100
#   [APROX-3] fator 1,5 (indiv+domiciliar) não aplicado — só 0,75.
# =============================================================================
class IndicadorV1(_BaseVinculo):
    codigo = "V1"
    nome = "Vínculo — Dimensão Cadastro"
    descricao_numerador = "Cadastros individuais (MICI) atualizados em 24 meses × 0,75"
    descricao_denominador = "População-parâmetro (município)"
    meta = 85.0  # referência: >85 = Ótimo (cvat_config.ESCORE_CADASTRO)

    def calcular(self) -> ResultadoIndicador:
        rows = query("""
            WITH atualizado AS (
                SELECT DISTINCT fci.co_fat_cidadao_pec
                FROM tb_fat_cad_individual fci
                JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fci.co_dim_tempo
                WHERE t.dt_registro >= (%(fim)s ::date - INTERVAL '24 months')::date
            )
            SELECT COUNT(*) AS n_mici
            FROM tb_fat_cidadao_pec c
            WHERE COALESCE(c.st_deletar, 0) = 0
              AND COALESCE(c.st_faleceu, 0) = 0
              AND c.co_seq_fat_cidadao_pec IN (SELECT co_fat_cidadao_pec FROM atualizado)
        """, self._params())
        n_mici = int((rows[0]["n_mici"] if rows else 0) or 0)
        pontos = cv.FATOR_CADASTRO["individual"] * n_mici   # 0,75 × N  [APROX-3]
        pop = self._pop_parametro()
        indice = 100 * pontos / pop if pop else 0.0
        return self._resultado(indice, pontos, cv.ESCORE_CADASTRO)


# =============================================================================
# V2 — Dimensão Acompanhamento (escore Y, 1,75–7,0)
#   pessoas com ≥1 atendimento em 12m, ponderadas por vulnerabilidade:
#     sem critério ×1,0 | idoso/criança ×1,2 | PBF ×1,3 | idoso/criança+PBF ×2,5
#   índice = Σ(pontos) / pop_parâmetro × 100
#   [APROX-1] só PBF (sem BPC).  [APROX-4] bônus satisfação = 0.
# =============================================================================
class IndicadorV2(_BaseVinculo):
    codigo = "V2"
    nome = "Vínculo — Dimensão Acompanhamento"
    descricao_numerador = "Pessoas acompanhadas (12m) ponderadas por vulnerabilidade"
    descricao_denominador = "População-parâmetro (município)"
    meta = 85.0  # referência: >85 = Ótimo (cvat_config.ESCORE_ACOMPANHAMENTO)

    def calcular(self) -> ResultadoIndicador:
        rows = query(f"""
            WITH acompanhados AS (
                SELECT DISTINCT fai.co_fat_cidadao_pec
                FROM tb_fat_atendimento_individual fai
                JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
                WHERE t.dt_registro >= (%(fim)s ::date - INTERVAL '12 months')::date
            ),
            base AS (
                SELECT
                    (EXTRACT(YEAR FROM AGE(%(fim)s ::date, tn.dt_registro)) <= 5
                     OR EXTRACT(YEAR FROM AGE(%(fim)s ::date, tn.dt_registro)) >= 60) AS idoso_crianca,
                    {_PBF_EXISTS} AS pbf
                FROM tb_fat_cidadao_pec c
                LEFT JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
                WHERE COALESCE(c.st_deletar, 0) = 0
                  AND COALESCE(c.st_faleceu, 0) = 0
                  AND c.co_dim_equipe_vinc > 1
                  AND c.co_seq_fat_cidadao_pec IN (SELECT co_fat_cidadao_pec FROM acompanhados)
            )
            SELECT
                COUNT(*) AS n_acompanhados,
                COALESCE(SUM(
                    CASE
                        WHEN idoso_crianca AND pbf           THEN %(pd)s
                        WHEN idoso_crianca AND NOT pbf       THEN %(pb)s
                        WHEN NOT idoso_crianca AND pbf       THEN %(pc)s
                        ELSE %(pa)s
                    END
                ), 0) AS pontos
            FROM base
        """, {
            **self._params(),
            "pa": cv.PESO_VULNERABILIDADE["sem_criterio"],
            "pb": cv.PESO_VULNERABILIDADE["idoso_ou_crianca"],
            "pc": cv.PESO_VULNERABILIDADE["bpc_ou_pbf"],
            "pd": cv.PESO_VULNERABILIDADE["idoso_crianca_e_bpc_pbf"],
        })
        pontos = float((rows[0]["pontos"] if rows else 0) or 0)
        pop = self._pop_parametro()
        indice = 100 * pontos / pop if pop else 0.0
        # [APROX-4] bônus satisfação = 0; escore de acompanhamento tem teto 7,0.
        return self._resultado(indice, pontos, cv.ESCORE_ACOMPANHAMENTO)


# =============================================================================
# V3 — Atualização cadastral 24m (auxiliar/diagnóstico)
#   % de cadastrados vivos com FCI atualizada em 24 meses. Insumo da Dimensão
#   Cadastro; mantido para diagnóstico de qualidade do cadastro.
# =============================================================================
class IndicadorV3(_BaseVinculo):
    codigo = "V3"
    nome = "Cadastro atualizado (24 meses)"
    descricao_numerador = "Cadastrados com FCI atualizada em 24 meses"
    descricao_denominador = "Cadastrados vivos"
    meta = 80.0

    def calcular(self) -> ResultadoIndicador:
        ini, fim = self.periodo
        rows = query("""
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
        """, {"fim": fim})
        row = rows[0] if rows else {"denominador": 0, "numerador": 0}
        return ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(row["numerador"] or 0), denominador=int(row["denominador"] or 0),
            componente=self.componente, bloco=self.bloco, meta=self.meta,
            nota_tecnica=self.nota_tecnica,
        )


def calcular_cvat(ano: int, quadrimestre: int) -> dict:
    """Escore final do Componente II = Escore Cadastro (X) + Escore Acompanhamento (Y).

    [APROX-4] bônus satisfação = 0. Retorna dict pronto para o painel/frontend.
    """
    x = IndicadorV1(ano, quadrimestre).calcular()
    y = IndicadorV2(ano, quadrimestre).calcular()
    bonus = 0.0  # [APROX-4]
    escore_acomp = min(y.escore + bonus, cv.TETO_ACOMPANHAMENTO)
    escore_final = round(x.escore + escore_acomp, 2)
    conceito = cv.classificar_final(escore_final)
    return {
        "componente": "VINCULO",
        "escore_cadastro": x.escore,
        "escore_acompanhamento": escore_acomp,
        "escore_final": escore_final,
        "conceito": conceito,
        "conceito_label": cv.CONCEITO_LABEL.get(conceito, ""),
        "cadastro": x.to_dict(),
        "acompanhamento": y.to_dict(),
    }
