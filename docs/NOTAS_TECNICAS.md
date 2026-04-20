# Notas Técnicas — Fórmulas dos Indicadores

## Fonte oficial vs. cálculo local

O eSUS Helper (e ferramentas semelhantes) costuma exibir **dois tipos de valor**:

1. **Valor oficial do SISAB** — o que o Ministério calculou depois do envio do
   quadrimestre. Vem num XML de retorno do SISAB e é exibido tal qual.
2. **Valor calculado localmente** — simulação com os dados atuais do banco PEC,
   útil para **previsão** (qual vai ser o meu indicador se eu enviar hoje?)
   e para **auditoria** (quais gestantes estão com registro incompleto?).

Este projeto faz o **segundo tipo**. Para o primeiro, basta importar o XML de
retorno do SISAB (feature futura).

---

## ISF-1 — Pré-natal: 6 consultas + 1ª até 12 semanas

**Fonte:** Nota Técnica SAPS/MS — Indicadores de Pagamento por Desempenho (Previne Brasil).
**Meta pactuada:** 45 %.

### Denominador
Nº de gestantes identificadas pela APS com **gestação ativa em algum momento do quadrimestre**.

Implementação (`sql/indicadores/isf_01.sql`):
- `tb_fat_rel_op_gestante` — tabela fato já consolidada pelo e-SUS
- Filtro: `dt_inicio_gestacao ≤ fim_Q` **E** (`dt_inicio_puerperio IS NULL` OU `> ini_Q`)

### Numerador
Gestantes do denominador que atendem **AMBOS** os critérios:

1. **≥ 6 consultas de pré-natal** registradas durante a gestação (entre
   `dt_inicio_gestacao` e `fim_Q`). Uma consulta de pré-natal é uma FAI
   (`tb_fat_atendimento_individual`) com `nu_idade_gestacional_semanas IS NOT NULL`.
2. **1ª consulta até 84 dias** após `dt_inicio_gestacao` (≡ 12 semanas).

### Observações

- O link usa `co_fat_cidadao_pec`, que cobre ~73 % das FAI; casos sem esse link
  podem aparecer em relatórios de inconsistência.
- A NT considera também coleta de exames (sífilis, HIV, urina) — isso está no **ISF-2**.
- O valor aqui calculado **antecipa** o envio ao SISAB. O valor oficial pode
  diferir por:
  - Ordem de eventos no momento do envio
  - Gestantes incluídas/excluídas por regras de cadastro e vinculação de equipe
  - Atualizações retroativas de prontuário
