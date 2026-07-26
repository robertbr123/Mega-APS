# Mega APS — contexto para assistentes

Plataforma de gestão da APS (FastAPI + React) que calcula **localmente** os
indicadores do e-SUS/PEC para **previsão e auditoria** antes do envio ao SIAPS.

## ⚠️ Trabalho em andamento — LEIA ANTES DE MEXER NOS INDICADORES
Migração do **Previne Brasil (ISF, legado)** para o **modelo vigente SIAPS**
(Qualidade C/B/M + Vínculo/CVAT). Todo o estado, as decisões já tomadas, os
pesos/cortes oficiais e o **checklist de verificação no Windows** estão em:

>  **`docs/HANDOFF-modelo-vigente.md`** — leia esse arquivo primeiro.

Resumo do que já está pronto: Componente Qualidade 100% (15/15 cortes oficiais,
validado contra a NT); Vínculo/CVAT reconstruído com 4 aproximações documentadas
(`[APROX-n]` em `app/indicadores/vinculo.py`); frontend com selo Legado/Vigente e
4 cores de conceito. **O SQL do Vínculo ainda não foi testado contra o banco** —
ver o checklist no handoff.

## Ambiente
- Banco: PostgreSQL do e-SUS PEC (Windows/produção). O star-schema (`tb_fat_*`/
  `tb_dim_*`) **não** está no `docs/schema.md`; descobrir colunas com
  `python -m app.db.schema_busca <tabela> --cols`.
- Rodar: `run-all.bat` (API 8080 + front 5173). Acesso somente-leitura ao banco.

## Notas de memória (assistente)
Os arquivos em `~/.claude/.../memory/` são por-máquina e **não** vão no git —
por isso o handoff canônico e versionado é `docs/HANDOFF-modelo-vigente.md`.
