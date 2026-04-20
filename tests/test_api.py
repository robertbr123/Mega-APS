"""Smoke test da API — roda sem subir servidor."""
from fastapi.testclient import TestClient
from app.api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    print("health:", r.status_code, r.json())
    assert r.status_code == 200


def test_index():
    r = client.get("/")
    print("index:", r.status_code, "len(body)=", len(r.text))
    assert r.status_code == 200


def test_isf01_q1_2026():
    r = client.get("/indicadores/isf/2026/1/ISF-01")
    print("ISF-01 2026/Q1:", r.json())
    assert r.status_code == 200
    body = r.json()
    assert body["codigo"] == "ISF-01"
    assert "numerador" in body and "denominador" in body


def test_listar():
    r = client.get("/indicadores/isf/2026/1")
    print("listar:", r.status_code, r.json())
    assert r.status_code == 200


if __name__ == "__main__":
    test_health()
    test_index()
    test_isf01_q1_2026()
    test_listar()
    print("\nTodos os smoke tests passaram.")
