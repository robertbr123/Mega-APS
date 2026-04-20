# Mega APS — Servidor Administrador

Backend + Painel web para **emitir e validar licenças** do Mega APS.

Roda em **outro servidor** (Dokploy). Os Mega APS instalados nas prefeituras
consultam esta API para saber se podem abrir.

## Estrutura

```
administrador/
├── backend/                 # FastAPI + SQLite + RSA
│   ├── app/
│   │   ├── main.py          # endpoints
│   │   ├── db.py            # SQLite (licenças, log de checks)
│   │   ├── crypto.py        # geração e assinatura RSA
│   │   ├── auth.py          # JWT
│   │   └── config.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/                # React + Vite (painel admin)
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Licencas.tsx
│   │   │   └── LicencaForm.tsx
│   │   └── components/Layout.tsx
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml       # Deploy Dokploy
└── README.md
```

## Deploy no Dokploy

### 1. Criar banco no Postgres
No seu PostgreSQL do Dokploy, crie o banco:
```sql
CREATE DATABASE administrador;
```
(Pode usar o mesmo usuário do Postgres; o backend cria as tabelas sozinho.)

### 2. Criar projeto
- Dokploy > New Project > Docker Compose
- Aponte para `administrador/docker-compose.yml` no Git
- Ou cole o conteúdo manualmente

### 3. Variáveis de ambiente (obrigatórias)
```env
ADMIN_USERNAME=admin
ADMIN_PASSWORD=<senha forte>
JWT_SECRET=<64 chars — gere com: python -c "import secrets; print(secrets.token_hex(32))">
DATABASE_URL=postgres://user:senha@<postgres-do-dokploy>:5432/administrador
CORS_ORIGINS=https://admin.licencas.seudominio.com.br
TRIAL_DIAS=30
```

> O host do Postgres é o **nome do service** interno do Dokploy (ex: `postgres` ou o nome que você deu). Conexão fica na rede privada — nem precisa expor porta.

### 4. Domínios (Dokploy cuida do SSL via Traefik)
- `api.licencas.seudominio.com.br` → `administrador-backend:8000`
- `admin.licencas.seudominio.com.br` → `administrador-frontend:80`

### 5. Chaves RSA no banco (automático)
Na primeira execução o backend:
1. Conecta no Postgres e cria as tabelas (licencas, check_log, chaves_rsa)
2. Gera automaticamente o par RSA 3072 bits
3. Salva as duas chaves na tabela `chaves_rsa`

**Benefício**: o backup do seu Postgres já cobre as chaves + licenças em um único snapshot. Sem volume físico separado.

## Pós-deploy

### Pegar a chave pública
```bash
curl https://api.licencas.seudominio.com.br/api/licenca/public-key
```

Copie o valor de `public_key_pem` e cole em
`C:\ESUS_PROPRIO\app\licenca\public_key.py` do Mega APS.

### Criar licença manual
Acesse `https://admin.licencas.seudominio.com.br` e faça login.

### Configurar cada instalação do Mega APS
No `.env` do Mega APS:
```env
LICENSE_SERVER_URL=https://api.licencas.seudominio.com.br
```

Na primeira execução, se o IBGE ainda não estiver cadastrado, o sistema cria
automaticamente um **trial de 30 dias**. Você vê no painel e decide renovar
(converter para licença paga) ou deixar expirar.

## Endpoints principais

**Públicos** (consumidos pelo Mega APS):
- `POST /api/licenca/check` — body `{ibge, install_uuid, versao, cidade, uf}` → retorna licença assinada
- `GET /api/licenca/public-key` — retorna chave pública RSA

**Admin** (autenticados com JWT):
- `POST /api/admin/login` — OAuth2 password flow
- `GET /api/admin/metricas` — dashboard
- `GET|POST /api/admin/licencas` — listar/criar
- `PATCH|DELETE /api/admin/licencas/{id}` — editar/excluir

## Segurança

- Todas as respostas de `/api/licenca/check` são **assinadas com RSA 3072 (PSS + SHA-256)**
- A chave pública embutida no Mega APS valida a assinatura
- **Impossível** falsificar resposta sem acesso ao volume `/data/private_key.pem`
- Cache local no Mega APS tolera 7 dias offline (configurável)

## Backup

**Backup do PostgreSQL já cobre tudo:** licenças + log de checks + chaves RSA.
Use o backup automático do Dokploy (ou `pg_dump` da base `administrador`).

> ⚠️ Se perder a tabela `chaves_rsa`, a próxima vez que o backend subir ele
> **gera chaves novas** — e todos os Mega APS instalados param de validar até
> você atualizar o `public_key.py` de cada instalação com a nova chave pública.
> Mantenha backup.
