mega-aps-cliente.zip
│
├── MegaAPS.exe          ← o executável principal (duplo clique para iniciar)
├── atualizar.bat        ← script de atualização futura
├── parar.bat            ← para o servidor
├── run.bat              ← alternativa de inicialização manual
├── requirements.txt     ← dependências Python (usadas pelo launcher)
├── versao.txt           ← versão atual (ex: 1.0.0)
├── .env.example         ← renomear para .env e configurar
│
├── app/                 ← backend Python (toda a pasta)
├── frontend/
│   ├── dist/            ← ⚠️ apenas esta subpasta! (frontend já compilado)
│   └── (mais nada)
└── docs/
    └── ATUALIZACAO.md   ← opcional, para referência