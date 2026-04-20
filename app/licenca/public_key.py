"""Chave pública RSA do servidor administrador — embutida no Mega APS em build-time.

Para atualizar:
  1. Acesse https://seu-servidor-admin/api/licenca/public-key
  2. Copie o valor de "public_key_pem"
  3. Cole abaixo (substituindo o PLACEHOLDER)
"""

PUBLIC_KEY_PEM = """-----BEGIN PUBLIC KEY-----
PLACEHOLDER-GERE-NO-PRIMEIRO-BOOT-DO-ADMINISTRADOR-E-COLE-AQUI
-----END PUBLIC KEY-----
"""
