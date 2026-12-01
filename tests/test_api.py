from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)
client.headers.update({"X-API-Key": "test-api-key"})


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


def test_login_retorna_token():
    r = client.post("/auth/login", json={"username": "test-admin", "password": "test-password"})
    assert r.status_code == 200
    assert r.json()["access_token"]


def test_quantidade_negativa_rejeitada():
    r = client.post("/produtos/", json={"nome": "Borracha", "sku": "B001", "preco": 1.0, "estoque": 5})
    pid = r.json()["id"]
    r = client.post("/vendas/", json={"cliente": "Teste", "itens": [{"produto_id": pid, "quantidade": -1}]})
    assert r.status_code == 422


def test_preco_negativo_rejeitado():
    r = client.post("/produtos/", json={"nome": "Lapiseira", "sku": "L001", "preco": -1})
    assert r.status_code == 422


def test_rotas_protegidas_rejeitam_sem_credencial():
    anonymous = TestClient(app)
    r = anonymous.get("/produtos/")
    assert r.status_code == 401


def test_relatorio_resumo():
    r = client.get("/vendas/relatorio/resumo")
    assert r.status_code == 200
    assert "quantidade_vendas" in r.json()


def test_rota_estoque_baixo():
    r = client.get("/produtos/estoque/baixo")
    assert r.status_code == 200
    assert isinstance(r.json(), list)
