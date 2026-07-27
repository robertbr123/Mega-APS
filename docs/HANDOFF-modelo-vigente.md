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
- Réguas especiais: **C1** cobertura crescente (≥70 = Ótimo, alinhado à meta — a
  "janela 50–70" anterior estava errada: penalizava 100% de acesso);
  **B3** janela invertida (≥3 e <10 = Ótimo);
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

## ✅ CHECKLIST DE VERIFICAÇÃO — EXECUTADO em 2026-07-26 (Windows/produção)
Rodado contra o banco e-SUS real (PostgreSQL 9.6.13 em `esus@localhost:5433`,
psycopg3). Município da instalação: **IPIXUNA/AM (IBGE 1301803)**, pop IBGE 31.172.
1. ✅ API sobe sem erro (`uvicorn app.api.main:app` → "Application startup complete").
2. ✅ **25/25 indicadores** rodam contra o banco sem erro (ISF + C/B/M + V1/V2/V3).
   Conceitos conferem com as réguas especiais: C1 100→Ótimo (cobertura crescente);
   B1 1,78→Ótimo
   (escala baixa); B3 18,65 invertido→Regular; M1 4,54 média→Ótimo; M2 86,94→Ótimo.
3. ✅ **SQL do Vínculo testado**: todas as tabelas/colunas do star-schema conferem
   (script de verificação bateu 7/7 tabelas). V1/V2/V3 e `calcular_cvat` executam
   e dão valores internamente consistentes (V1 num 11.620 ≈ 0,75 × 15.494 do V3).
   Para 2025 Q3: Cadastro 0,75 + Acompanhamento 3,50 = **escore 4,25 → Regular**.

### 🐛 2 bugs REAIS encontrados e corrigidos nesta verificação
- **`cvat_config` não tinha `CONCEITO_LABEL`/`CONCEITO_VALOR`** → `vinculo._resultado`
  quebrava com `AttributeError` (V1/V2/`calcular_cvat` 100% inoperantes). Corrigido:
  `cvat_config` reexporta os dois mapas de `faixas.py` (fonte única de verdade).
- **`vinculo._pop_parametro()` lia só `settings.populacao`** (=0 neste banco, pois a
  auto-descoberta de `config.py` procura `tb_municipio`, que **não existe** aqui — só
  `tb_dim_municipio`). Resultado: CVAT zerava silenciosamente. Corrigido: agora lê
  `config_store["municipio.populacao"]` (onde o admin grava via PUT /config) com
  fallback para `settings`. População de Ipixuna gravada no config_store para o teste.

### 🔌 Agregado VIGENTE ligado na API + front (era pendência — feito)
- `listar_por_componente` agora devolve `vigente`: para Qualidade/Bucal/eMulti a
  **nota 0–10** (`faixas.nota_componente` + `classificar_componente`); para Vínculo
  o **escore CVAT** (`calcular_cvat`). O `isf_final` legado (média Previne) continua
  no payload para comparação. Verificado in-process: Qualidade 5,0→Bom, Bucal 5,5→Bom,
  eMulti 10,0→Ótimo, Vínculo 4,25→Regular. `nota_componente` agora aceita dicts.
  Guard: com escopo de equipe (sem conceito no caminho filtrado) retorna `erro` e o
  card se oculta em vez de mostrar 0,00/Regular.
- Front: `api.ts` ganhou tipo `AgregadoVigente`; `ComponentePage.tsx` mostra um card
  headline com a nota/escore vigente + banda de conceito. Type-check limpo.

### Ainda por fazer
4. Comparar V1/V2/escore final com o SIAPS oficial e calibrar as `[APROX-1..4]`
   (só possível com um quadrimestre já publicado no SIAPS para Ipixuna).
   ⚠️ **Atenção ao dado**: há ~130k `tb_fat_cad_individual` para município de ~31k hab
   (base de demonstração/histórica?) — validar se o denominador/população faz sentido
   antes de confiar nos índices absolutos.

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
