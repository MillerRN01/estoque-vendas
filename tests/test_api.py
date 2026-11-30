from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_criar_e_listar_produto():
    r = client.post("/produtos/", json={"nome": "Caneta", "sku": "C001", "preco": 2.5})
    assert r.status_code == 201
    pid = r.json()["id"]
    r2 = client.get(f"/produtos/{pid}")
    assert r2.status_code == 200
    assert r2.json()["nome"] == "Caneta"


def test_criar_venda():
    r = client.post("/produtos/", json={"nome": "Caneta", "sku": "C003", "preco": 2.5, "estoque": 10})
    pid = r.json()["id"]
    r = client.post("/vendas/", json={"cliente": "Joao", "itens": [{"produto_id": pid, "quantidade": 2, "preco_unit": 2.5}]})
    assert r.status_code == 201
    assert r.json()["total"] == 5.0
