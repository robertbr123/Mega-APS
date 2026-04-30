"""SSE broadcaster do painel de monitoramento.

Modelo: 1 fila por cliente conectado. publish() coloca o mesmo evento em todas.
Eventos atuais:
  - "ping"          — keepalive a cada 25s
  - "indicadores"   — quando o cache de indicadores é recalculado
  - "alertas"       — quando os alertas devem ser revalidados
  - "visitas"       — quando há novas visitas ACS hoje
  - "bpa"           — quando produção do mês atualiza
"""
from __future__ import annotations

import asyncio
import json
import time
from typing import AsyncIterator

_clientes: set[asyncio.Queue] = set()
_lock = asyncio.Lock()


async def _add() -> asyncio.Queue:
    q: asyncio.Queue = asyncio.Queue(maxsize=64)
    async with _lock:
        _clientes.add(q)
    return q


async def _remove(q: asyncio.Queue) -> None:
    async with _lock:
        _clientes.discard(q)


def publish(tipo: str, dados: dict | None = None) -> None:
    """Pode ser chamado de qualquer thread / contexto. Faz best-effort para
    enfileirar nas filas dos clientes conectados — se a fila estiver cheia, descarta."""
    payload = {"tipo": tipo, "dados": dados or {}, "ts": int(time.time())}
    snapshot = list(_clientes)
    for q in snapshot:
        try:
            q.put_nowait(payload)
        except asyncio.QueueFull:
            pass


async def stream() -> AsyncIterator[str]:
    """Gerador de chunks SSE (text/event-stream)."""
    q = await _add()
    # Hello inicial
    yield f"event: hello\ndata: {json.dumps({'ts': int(time.time())})}\n\n"
    try:
        while True:
            try:
                msg = await asyncio.wait_for(q.get(), timeout=25.0)
                yield f"event: {msg['tipo']}\ndata: {json.dumps(msg)}\n\n"
            except asyncio.TimeoutError:
                yield "event: ping\ndata: {}\n\n"
    finally:
        await _remove(q)
