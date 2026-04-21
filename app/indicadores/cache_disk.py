"""Cache de 24h persistido em disco para resultados dos indicadores.

Estrutura do arquivo JSON (indicadores.cache.json):
{
  "<chave>": {
    "ts": 1713000000.0,        # timestamp Unix do cálculo
    "dados": { ... }            # payload serializado
  }
}

Chaves usadas:
  "isf_lista:{ano}:{q}"       – resultado de /indicadores/isf/{ano}/{q}
  "detalhe:{codigo}:{ano}:{q}" – linhas do detalhe de cada indicador
"""
from __future__ import annotations

import json
import threading
from datetime import datetime
from pathlib import Path
from time import time

_CACHE_FILE = Path("./indicadores.cache.json").resolve()
_TTL_SECONDS = float(24 * 3600)   # 24 horas
_lock = threading.Lock()


# ---------------------------------------------------------------------------
# Helpers internos
# ---------------------------------------------------------------------------

def _load_all() -> dict:
    if not _CACHE_FILE.exists():
        return {}
    try:
        return json.loads(_CACHE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_all(data: dict) -> None:
    try:
        _CACHE_FILE.write_text(json.dumps(data, ensure_ascii=False, default=str), encoding="utf-8")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------

def get(chave: str) -> dict | list | None:
    """Retorna o valor em cache se existir e não tiver expirado; senão None."""
    with _lock:
        store = _load_all()
        entry = store.get(chave)
        if not entry:
            return None
        if time() - entry["ts"] > _TTL_SECONDS:
            return None
        return entry["dados"]


def set_(chave: str, dados) -> None:
    """Persiste dados em cache com timestamp atual."""
    with _lock:
        store = _load_all()
        store[chave] = {"ts": time(), "dados": dados}
        _save_all(store)


def invalidar(chave: str | None = None) -> None:
    """Remove uma chave ou limpa todo o cache se chave=None."""
    with _lock:
        if chave is None:
            _save_all({})
        else:
            store = _load_all()
            store.pop(chave, None)
            _save_all(store)


def status() -> list[dict]:
    """Retorna lista com info de cada entrada: chave, calculado_em, expira_em, expirado."""
    now = time()
    with _lock:
        store = _load_all()
    resultado = []
    for chave, entry in store.items():
        ts = entry.get("ts", 0)
        expirado = (now - ts) > _TTL_SECONDS
        resultado.append({
            "chave": chave,
            "calculado_em": datetime.utcfromtimestamp(ts).strftime("%d/%m/%Y %H:%M:%S") + " UTC",
            "ts": ts,
            "expira_em_horas": round((_TTL_SECONDS - (now - ts)) / 3600, 1) if not expirado else 0,
            "expirado": expirado,
        })
    return sorted(resultado, key=lambda x: x["chave"])


def chaves_periodo(ano: int, quadrimestre: int) -> list[str]:
    """Lista todas as chaves de cache relacionadas a um período."""
    prefixo = f":{ano}:{quadrimestre}"
    with _lock:
        store = _load_all()
    return [k for k in store if k.endswith(prefixo)]
