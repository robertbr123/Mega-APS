"""Cria usuário admin inicial. Rode uma vez após instalação."""
from __future__ import annotations

import sys
from app.auth import users_db
from app.auth.security import hash_password


def seed_admin(username: str = "admin", password: str = "admin123", full_name: str = "Administrador"):
    users_db.init_db()
    if users_db.get_user(username):
        print(f"Usuário '{username}' ja existe.")
        return
    uid = users_db.create_user(
        username=username, full_name=full_name,
        password_hash=hash_password(password), role="admin",
    )
    print(f"OK  Usuario '{username}' criado (id={uid}) com senha '{password}'")
    print("IMPORTANTE: troque a senha no primeiro login.")


if __name__ == "__main__":
    u = sys.argv[1] if len(sys.argv) > 1 else "admin"
    p = sys.argv[2] if len(sys.argv) > 2 else "admin123"
    seed_admin(u, p)
