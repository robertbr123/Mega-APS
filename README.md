# Mega APS

Plataforma integrada de **gestão da Atenção Primária à Saúde** — indicadores
do Previne Brasil, Componente Qualidade (eSF, eSB, eMulti), Vínculo
Territorial, PSE e acompanhamento georreferenciado de visitas ACS.

## Módulos

1. **Indicadores**: ISF (7) + Qualidade eSF (7) + Saúde Bucal (6) + eMulti (2) + Vínculo CVAT (3) + PSE (2)
2. **BPA** — produção por profissional / procedimento / unidade
3. **Cadastro** — duplicidades, atualização, busca ativa
4. **Território** — ACS, microáreas, famílias
5. **Mapa de Visitas** — georreferenciamento das visitas do e-SUS Território
6. **Pacientes** — ficha completa com histórico de atendimentos
7. **Autenticação** — JWT + 7 perfis (admin, gestor, médico, enfermeiro, odonto, técnico, ACS)

## Stack

- **Backend**: Python 3.14 · FastAPI · psycopg3 · JWT/bcrypt
- **Frontend**: React 18 · TypeScript · Vite · Tailwind · TanStack Query · React-Leaflet

## Como rodar

```bash
# Primeira instalação:
pip install -r requirements.txt
copy .env.example .env                 # edite credenciais PG
python -m app.auth.seed                # cria admin inicial
cd frontend && npm install --legacy-peer-deps

# Dia-a-dia:
run-all.bat                            # sobe API (8080) + front (5173)
```

Acesse http://localhost:5173 — o usuário admin é criado no primeiro seed.

## Referências técnicas

- NT SAPS/MS — Indicadores do Previne Brasil
- Portaria GM/MS 7.639/2025 — SIAPS (sucessor do SISAB)
- Portaria GM/MS 635/2023 — eMulti
- NT 30/2024 CGEDESS/SAPS — Ciclo PSE 2025/2026
- Dicionário de dados e-SUS APS
