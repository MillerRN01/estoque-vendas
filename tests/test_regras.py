import uuid
from pathlib import Path

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)
client.headers.update({"X-API-Key": "test-api-key"})
anon = TestClient(app)


def sku():
    return "T-" + uuid.uuid4().hex[:10]


def criar_produto(**extra):
    body = {"nome": "Produto Teste", "sku": sku(), "preco": 10.0, "estoque": 10}
    body.update(extra)
    r = client.post("/produtos/", json=body)
    assert r.status_code == 201, r.text
    return r.json()


def test_imagens_estaticas_sao_publicas():
    r = anon.get("/data/images/produto_1.jpg")
    assert r.status_code == 200


def test_interface_local_e_publica():
    r = anon.get("/ui/")
    assert r.status_code == 200
    assert "Estoque" in r.text


def test_preflight_cors_nao_e_bloqueado_pela_autenticacao():
    r = anon.options(
        "/produtos/",
        headers={
            "Origin": "https://millerrn01.github.io",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "x-api-key",
        },
    )
    assert r.status_code in (200, 400)
    assert r.status_code != 401


def test_put_sku_duplicado_retorna_400():
    a = criar_produto()
    b = criar_produto()
    r = client.put(f"/produtos/{b['id']}", json={"nome": "B", "sku": a["sku"], "preco": 1})
    assert r.status_code == 400
    assert "SKU" in r.json()["detail"]


def test_put_mantem_sku_proprio_e_imagem_quando_omitida():
    p = criar_produto(imagem_url="/data/images/produto_1.jpg")
    r = client.put(f"/produtos/{p['id']}", json={"nome": "Renomeado", "sku": p["sku"], "preco": 12})
    assert r.status_code == 200
    data = r.json()
    assert data["nome"] == "Renomeado"
    assert data["imagem_url"] == "/data/images/produto_1.jpg"


def test_movimentacao_tipo_invalido_rejeitado():
    p = criar_produto(estoque=5)
    r = client.post(f"/produtos/{p['id']}/movimentar", json={"tipo": "qualquer", "quantidade": 2})
    assert r.status_code == 422
    assert client.get(f"/produtos/{p['id']}").json()["estoque"] == 5


def test_movimentacoes_registram_delta_e_historico():
    p = criar_produto(estoque=10)  # gera entrada inicial +10
    pid = p["id"]
    assert client.post(f"/produtos/{pid}/movimentar", json={"tipo": "entrada", "quantidade": 5}).json()["estoque"] == 15
    assert client.post(f"/produtos/{pid}/movimentar", json={"tipo": "saida", "quantidade": 3}).json()["estoque"] == 12
    assert client.post(f"/produtos/{pid}/movimentar", json={"tipo": "ajuste", "quantidade": 4}).json()["estoque"] == 4
    r = client.get(f"/produtos/{pid}/movimentacoes")
    assert r.status_code == 200
    movs = r.json()
    assert [(m["tipo"], m["quantidade"]) for m in movs] == [
        ("ajuste", -8),
        ("saida", -3),
        ("entrada", 5),
        ("entrada", 10),
    ]
    assert "ajuste de 12 para 4" in movs[0]["observacao"]


def test_saida_sem_estoque_nao_altera_saldo():
    p = criar_produto(estoque=2)
    r = client.post(f"/produtos/{p['id']}/movimentar", json={"tipo": "saida", "quantidade": 5})
    assert r.status_code == 400
    assert client.get(f"/produtos/{p['id']}").json()["estoque"] == 2


def test_movimentacoes_produto_inexistente_404():
    assert client.get("/produtos/999999/movimentacoes").status_code == 404


def test_venda_usa_preco_do_catalogo():
    p = criar_produto(preco=7.5, estoque=5)
    r = client.post(
        "/vendas/",
        json={"cliente": "Teste", "itens": [{"produto_id": p["id"], "quantidade": 2, "preco_unit": 0.01}]},
    )
    assert r.status_code == 201
    assert r.json()["total"] == 15.0
    assert client.get(f"/produtos/{p['id']}").json()["estoque"] == 3


def test_venda_com_falha_no_segundo_item_nao_deixa_residuo():
    a = criar_produto(estoque=5)
    b = criar_produto(estoque=1)
    antes = len(client.get("/vendas/").json())
    r = client.post(
        "/vendas/",
        json={
            "cliente": "Rollback",
            "itens": [
                {"produto_id": a["id"], "quantidade": 2},
                {"produto_id": b["id"], "quantidade": 5},
            ],
        },
    )
    assert r.status_code == 400
    assert len(client.get("/vendas/").json()) == antes
    assert client.get(f"/produtos/{a['id']}").json()["estoque"] == 5
    assert client.get(f"/produtos/{b['id']}").json()["estoque"] == 1


def test_remover_produto_com_venda_e_bloqueado():
    p = criar_produto(estoque=5)
    client.post("/vendas/", json={"cliente": "X", "itens": [{"produto_id": p["id"], "quantidade": 1}]})
    r = client.delete(f"/produtos/{p['id']}")
    assert r.status_code == 409
    assert client.get(f"/produtos/{p['id']}").status_code == 200


def test_remover_produto_remove_movimentacoes():
    p = criar_produto(estoque=3)
    r = client.delete(f"/produtos/{p['id']}")
    assert r.status_code == 204
    # Movimentacoes orfas nao devem existir: endpoint retorna 404 pois produto sumiu.
    assert client.get(f"/produtos/{p['id']}/movimentacoes").status_code == 404


def test_upload_rejeita_tipo_e_conteudo_invalidos():
    p = criar_produto()
    r = client.post(
        f"/produtos/{p['id']}/imagem",
        files={"file": ("foto.gif", b"GIF89a....", "image/gif")},
    )
    assert r.status_code == 415
    r = client.post(
        f"/produtos/{p['id']}/imagem",
        files={"file": ("falso.png", b"nao e png de verdade", "image/png")},
    )
    assert r.status_code == 415


def test_upload_valido_salva_na_pasta_correta_e_e_publico():
    p = criar_produto()
    png_header = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    r = client.post(
        f"/produtos/{p['id']}/imagem",
        files={"file": ("foto.png", png_header, "image/png")},
    )
    assert r.status_code == 200, r.text
    url = r.json()["imagem_url"]
    assert url.startswith("/data/images/produto_")
    assert (Path(__file__).resolve().parents[1] / "data" / "images" / Path(url).name).is_file()
    assert anon.get(url).status_code == 200
    # Excluir o produto (sem vendas) tambem remove o arquivo enviado.
    assert client.delete(f"/produtos/{p['id']}").status_code == 204
    assert not (Path(__file__).resolve().parents[1] / "data" / "images" / Path(url).name).exists()
