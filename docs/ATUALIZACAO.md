# Sistema de Atualização — Mega APS

## Visão Geral

O Mega APS possui um sistema de atualização automática integrado ao servidor administrador.
O fluxo completo é:

```
Painel Admin → define versão + URL do ZIP
      ↓
Servidor assina o payload (check_licenca)
      ↓
Cliente recebe versao_disponivel + url_download em cada check
      ↓
Frontend exibe banner "Nova versão disponível"
      ↓
Admin local clica "Atualizar agora"
      ↓
atualizar.bat executa: download → extração → cópia → pip → recompila exe → npm build → reinicia
```

---

## Parte 1 — Configurar no Painel Administrador

1. Acesse o painel em `https://megaaps.linket.com.br`
2. Navegue até **Configurações do sistema**
3. Preencha os campos na seção **Atualização de versão**:
   - **Versão disponível**: ex. `1.2.0` (deve ser maior que a versão instalada nos clientes)
   - **URL de download**: URL direta do arquivo ZIP no GitHub Releases
     ```
     https://github.com/sua-org/mega-aps/releases/download/v1.2.0/mega-aps.zip
     ```
4. Clique em **Salvar configurações**

A partir desse momento, todos os clientes que fizerem check de licença receberão a informação
da nova versão no próximo ciclo (até 2 minutos ou reinicialização).

---

## Parte 2 — Preparar o ZIP de Release

O ZIP deve conter a estrutura completa do projeto na raiz (ou em uma subpasta — detectada automaticamente).

### Estrutura esperada:
```
mega-aps.zip
└── mega-aps-v1.2.0/        ← subpasta raiz (opcional, detectada pelo atualizar.bat)
    ├── app/
    ├── frontend/
    ├── launcher.py
    ├── requirements.txt
    ├── versao.txt           ← OBRIGATÓRIO: conteúdo = "1.2.0"
    ├── atualizar.bat
    ├── compilar-exe.bat
    └── run.bat
```

### Arquivo `versao.txt`
O número da versão instalada é lido de `versao.txt` na raiz do projeto.
Sem este arquivo o sistema reporta `1.0.0`.

**Importante:** atualize `versao.txt` antes de gerar o ZIP. O conteúdo deve ser apenas a versão:
```
1.2.0
```

### O que é preservado durante a atualização (não sobrescrito):
| Arquivo/Pasta | Motivo |
|---|---|
| `.env` | Configurações locais (banco, portas) |
| `licenca.*` | Todos os arquivos de licença |
| `*.cache` | Caches locais |
| `indicadores.cache.json` | Cache de indicadores |
| `users.db` | Banco de usuários locais |
| `dist/` | Frontend compilado (reconstruído no passo 7) |
| `node_modules/` | Dependências npm |
| `.git/` | Repositório git |

---

## Parte 3 — Fluxo no Cliente

### Automático (com internet)
1. O banner azul aparece no topo do sistema: **"Nova versão disponível: 1.2.0"**
2. Apenas usuários com role `admin` veem o botão **"Atualizar agora"**
3. Ao clicar, o backend executa `atualizar.bat` em background e retorna imediatamente
4. O sistema exibe "Atualização iniciada. O servidor será reiniciado em instantes."
5. Após ~2-5 minutos, o sistema reinicia automaticamente com a nova versão

### Manual (sem acesso ao painel)
Execute diretamente na máquina do cliente:
```bat
atualizar.bat https://github.com/.../mega-aps.zip
```

---

## Parte 4 — O que o `atualizar.bat` faz (passo a passo)

| Passo | Ação |
|---|---|
| 1/7 | Aguarda 5s para encerramento gracioso do servidor |
| 2/7 | Baixa o ZIP via `Invoke-WebRequest` (PowerShell) |
| 3/7 | Extrai o ZIP, detecta subpasta raiz automaticamente |
| 4/7 | Copia arquivos com `robocopy` preservando `.env`, `licenca.*`, `*.cache`, `users.db` |
| 5/7 | Executa `pip install -r requirements.txt` |
| 6/7 | Recompila `MegaAPS.exe` com **PyArmor** (ofuscação) + **PyInstaller** (empacotamento) |
| 7/7 | Executa `npm install` + `npm run build` para reconstruir o frontend |
| Fim | Encerra processos nas portas 8080/5173 e reinicia o `MegaAPS.exe` |

---

## Parte 5 — Compilar manualmente (`compilar-exe.bat`)

Para gerar o `MegaAPS.exe` sem fazer uma atualização completa:

```bat
compilar-exe.bat
```

O script:
1. Instala PyInstaller e PyArmor se necessário
2. Ofusca o código com `pyarmor gen --recursive`
3. Empacota com PyInstaller (`--onefile --noconsole`)
4. Usa `icone.ico` se existir na pasta raiz
5. Gera `MegaAPS.exe` na pasta raiz do projeto
6. Limpa arquivos temporários de build

---

## Parte 6 — Troubleshooting

### Banner não aparece nos clientes
- Verifique se `versao_disponivel` e `url_download` foram salvos nas Configurações do admin
- Bug comum: campos vazios na API — confirme que a versão do servidor admin tem o `ConfigIn` com os campos `versao_disponivel` e `url_download`
- A versão disponível deve ser **maior** que `versao.txt` instalado no cliente (comparação semântica)

### "URL de download não configurada"
O endpoint `/api/sistema/atualizar` retorna este erro quando `url_download` está vazio no estado da licença. Preencha no painel admin e aguarde o próximo check (até 2 min).

### Atualização falhou na recompilação do exe
O script continua mesmo se PyArmor falhar — compila sem ofuscação como fallback. O `MegaAPS.exe` anterior é mantido se tudo falhar.

### Frontend não atualiza visualmente após update
O `atualizar.bat` executa `npm run build` mas se falhar o `dist/` anterior é mantido. Verifique manualmente:
```bat
cd frontend
npm install
npm run build
```

### Sistema não reinicia após atualização
O `atualizar.bat` encerra processos nas portas 8080 e 5173 e reinicia o `MegaAPS.exe`. Se falhar, inicie manualmente com duplo clique em `MegaAPS.exe` ou execute `run.bat`.

---

## Parte 7 — Versão após aprovação de trial

Após aprovar um trial no painel, o sistema do cliente desbloqueará na próxima verificação de licença (automática a cada 30s quando na tela de espera, ou 2 min no uso normal).

Para forçar verificação imediata, o cliente pode clicar em **"Verificar aprovação agora"** na tela de espera.
