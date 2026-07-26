# HANDOFF — Migração para o Modelo Vigente SIAPS

> Documento de continuidade. Se você é um assistente abrindo este projeto,
> **leia isto antes de mexer nos indicadores.** Ele registra decisões já tomadas
> para não repetir perguntas nem refazer trabalho.

## Objetivo do trabalho
Atualizar o Mega APS do **Previne Brasil (bloco ISF, agora LEGADO)** para o
**modelo vigente de cofinanciamento** (Portaria GM/MS 3.493/2024 · SIAPS):
Componente Qualidade (C/B/M) + Componente Vínculo/CVAT.

Decisões do usuário (já confirmadas):
- ISF fica **visível como "Legado"** (não remover).
- Usar **conceito** (Ótimo/Bom/Suficiente/Regular) no lugar do binário atingiu/não.
- Fronteira: seguir a **ficha técnica ao pé da letra** (ex.: ">75" → 75,00 = Bom).

## Fontes oficiais (PDFs conferidos)
NT 6/2025-DEAPS (metodologia geral + pesos); Nota Metodológica de Vínculo/CVAT
(Portaria SAPS/MS 161/2024); fichas técnicas C1–C7, B1–B6, M1–M2 (o **item 30**
de cada ficha traz a régua de corte do indicador).

## Mecânica oficial (travada e validada)
- Conceito→valor: **Ótimo 1,00 · Bom 0,75 · Suficiente 0,50 · Regular 0,25**.
- **Nota Qualidade = Σ(valor × peso)**; pesos somam 10 por bloco.
  - Pesos C: C1=1 C2=2 C3=2 C4=1 C5=1 C6=1 C7=2
  - Pesos B: B1=2 B2=2 B3=2 **B4=1 B5=2** B6=1
  - Pesos M: M1=6 M2=4
  - ⚠️ **B4/B5 estão invertidos** no app/fichas vs o Quadro 3 da NT:
    no app **B4=Escovação (peso 1)** e **B5=Procedimentos preventivos (peso 2)**.
    Os pesos seguem o NOME do indicador — já corrigido em `faixas.py`.
- Bandas finais: Qualidade `>7,5/5–7,5/2,6–4,9/≤2,5`; Vínculo `>8,5/7–8,5/5–6,9/<5`.
- Motor validado: reproduz os 3 exemplos da NT → notas **8,5 / 7,75 / 9,0**.
- Réguas especiais: **C1** janela 50–70; **B3** janela invertida (≥3 e <10 = Ótimo);
  **B5** janela com bordas mistas; **M1** é **média** (não %); M2/B1/B4/B6 % escala baixa.

## Arquivos entregues (lógica testada; SQL ainda NÃO rodado em banco)
- `app/indicadores/faixas.py` — motor da Qualidade; **15/15 cortes preenchidos**.
- `app/indicadores/cvat_config.py` — escores oficiais do Vínculo.
- `app/indicadores/vinculo.py` — CVAT 2 dimensões: V1=Cadastro, V2=Acompanhamento
  (ponderado idade/PBF), V3=atualização 24m auxiliar; `calcular_cvat(ano,q)`.
- `app/indicadores/base.py` — ResultadoIndicador ganhou `modelo`, `conceito`,
  `conceito_label`, `conceito_valor`, `escore`; `valor` respeita escala "media".
- `app/indicadores/registry.py` — COMPONENTES marcados LEGADO(ISF)/VIGENTE.
- Frontend: `lib/utils.ts` (helpers de conceito), `lib/api.ts` (tipos novos),
  `pages/ComponentePage.tsx` (selo Legado/Vigente + 4 cores + distribuição + escore),
  `pages/IndicadoresList.tsx` (selo Legado no ISF). Type-check limpo.

## 4 APROXIMAÇÕES do CVAT (marcadas `[APROX-n]` em `vinculo.py`)
1. **BPC** sem fonte no PEC → vulnerabilidade só com Bolsa Família (PBF).
2. **Tipo de equipe/porte** ausente no star-schema → pop-parâmetro = `settings.populacao`.
3. **Elo MICI↔MICDT** por cidadão inexistente → fator 1,5 não aplicado (só 0,75).
4. **Satisfação "Meu SUS Digital"** externa ao PEC → bônus = 0.

## ✅ CHECKLIST DE VERIFICAÇÃO (rodar no Windows com o banco e-SUS ligado)
O ambiente Mac de desenvolvimento **não tem psycopg nem o Postgres**, então
**nenhum SQL foi executado**. Na produção Windows:
1. `run-all.bat` → confirmar que a API sobe sem erro de import.
2. Abrir cada componente vigente no front (Qualidade, Bucal, eMulti) → ver as
   4 cores de conceito + distribuição; conferir 1–2 indicadores manualmente.
3. **Testar o SQL novo do Vínculo** (`vinculo.py` V1/V2/V3 e `calcular_cvat`).
   O `docs/schema.md` NÃO cobre o star-schema (`tb_fat_*`/`tb_dim_*`); confirmar
   nomes reais de coluna com `python -m app.db.schema_busca fat_cad_individual --cols`.
   Pontos de risco: `tb_fat_cad_individual.co_dim_tempo`, `AGE()/EXTRACT` de idade,
   o `EXISTS` de `tb_cidadao_bolsa_familia` (tp_documento CPF/CNS).
4. Comparar V1/V2/escore final com o SIAPS oficial e calibrar as `[APROX-1..4]`.

## Pendências (depois da verificação)
- API: `isf_final` usa a fórmula Previne para todos os componentes. Para os
  vigentes, expor a nota via `faixas.nota_componente` e o escore CVAT via
  `calcular_cvat` em `routes_painel.py`/`main.py` (o front já aceita os campos).
- Refinar as 4 aproximações quando houver fonte (BPC, tipo de equipe, MICI↔MICDT).
- `Dashboard.tsx` ainda usa o binário `atingiu_meta` (pode ganhar conceito depois).
- Não há testes automatizados reais (só scripts de debug em `tests/`).

## Higiene de repo (não bloqueia, mas fazer antes de repo público)
`.secret_key`, `users.db`, `licenca.*`, `frontend/node_modules/` e os `.exe`
estão versionados no git — remover (`git rm --cached`), ajustar `.gitignore` e
**rotacionar a secret key**.
