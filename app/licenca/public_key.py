"""Chave pública RSA do servidor administrador.

Esta chave é usada como FALLBACK de segurança quando o sistema está offline
e o cache local já expirou. Em operação normal, a chave é buscada
automaticamente do servidor e cacheada em disco.

Se o servidor gerar novas chaves RSA, o cliente busca automaticamente
a nova chave pública na próxima verificação online.
"""

# Chave pública atual do servidor — atualizada automaticamente em operação normal.
# Serve de fallback offline para validar o cache local.
PUBLIC_KEY_PEM = """-----BEGIN PUBLIC KEY-----
MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEArN/R9z8FI6fdT0D/6d3q
z2bpFUC7cjvNjfIbmyiS8FRgJGAfRUwkfSXmmdzVqRfUJYY6MtBehfgvrGs4fenc
SqdgeZbQhRcBfKUPxenO6q8KNnTuskItAkeMDYRk+nocTMJyGw3lgDEULJ0tuldI
S6iFaYIKUWF1hSo9tP7DY1yy+4z+3A9WsiAUcI/uBp2ZZwjJr4rA9k+yllHD97pP
qgUeZfEM2Na4t+n/hPbH1H7OtGzydEzeFcsYN1u9d/3UUyyU4Ife1UH2yol6gqTw
XUw91doq44GlpEptrdP67UNLyRtbLPbqXVydaV+BuKTsR+/nmCwAbpk2HGfVSWV+
7mmgnbcg1XKqlzHF9pHqpKKJuuChu8EflhEs1RD4m0Avh0frBrDs/TRWu904A6+1
NlZQESD/hy6o7GhnDV4Kax+fPqz2BS5OI3di6qqxUmOYhCmrccZ7eDQk4a5QIe/5
7zLTp3tOxsAE3IP9rkeOalW2m79GOP/5ewYcxwwCDYKNAgMBAAE=
-----END PUBLIC KEY-----
"""
