# Estoque e Vendas

[![Python](https://img.shields.io/badge/Python-3.12+-blue?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Tests](https://img.shields.io/badge/tests-4%20passing-brightgreen)](#testes)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-online-blue)](https://millerrn01.github.io/estoque-vendas/)

Sistema profissional de **gestão de estoque e vendas** em Python, com API REST, persistência em SQLite, previsão de demanda, alertas de estoque baixo e frontend web.

## Funcionalidades
- CRUD de produtos com SKU, categoria, preço, custo, estoque e mínimo
- Movimentação de estoque (entrada/saída/ajuste) com histórico
- Registro de vendas com baixa automática de estoque
- Alertas de estoque baixo
- Previsão de demanda por produto (média móvel)
- Resumo de vendas e valor de estoque
- Frontend responsivo (Tailwind) publicado no GitHub Pages
- API key opcional e CORS configurável

## Stack
FastAPI, SQLAlchemy, SQLite, Pydantic, Pandas, NumPy, Scikit-learn, Uvicorn, pytest

## Arquitetura
```
src/
  api/        # rotas FastAPI (produtos, vendas)
  models/     # modelos SQLAlchemy
  database.py # engine e sessão
  agents/     # agentes de IA (extensível)
  mcp/        # servidores MCP (extensível)
tests/        # pytest
docs/         # frontend (GitHub Pages)
data/         # datasets reais
```

## Como iniciar
```powershell
cd "E:\Projetos\2 - Estoque e Vendas"
python iniciar.py
```
Ou manualmente:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.api.main:app --port 8001 --reload
```

## Endpoints principais
| Método | Rota | Descrição |
|---|---|---|
| GET | /health | Status |
| GET | /produtos/ | Listar produtos |
| POST | /produtos/ | Criar produto |
| GET | /produtos/{id} | Obter produto |
| PUT | /produtos/{id} | Atualizar produto |
| DELETE | /produtos/{id} | Remover produto |
| POST | /produtos/{id}/movimentar | Movimentar estoque |
| GET | /produtos/estoque/baixo | Estoque baixo |
| GET | /vendas/ | Listar vendas |
| POST | /vendas/ | Registrar venda |
| GET | /vendas/previsao/{id} | Previsão de demanda |
| GET | /vendas/relatorio/resumo | Resumo de vendas |

## Testes
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
Resultado: 4 testes passando.

## Dados reais
- `data/grocery_inventory_sales.csv` (dataset de inventário e vendas de supermercado)

## Agentes e MCPs recomendados
Multi-Agent Sales/Inventory (smolagents), agentic-inventory-management, walmart-agentic-ai, 0x-agent (AutoClose), mcp-pandas

## Segurança
- Segredos via `.env` (nunca commitado)
- CORS configurável via `CORS_ORIGINS`
- API key opcional via header `X-API-Key`
- Validação com Pydantic
- `.gitignore` exclui venv, referências e bancos locais

## Links
- Repositório: https://github.com/MillerRN01/estoque-vendas
- GitHub Pages: https://millerrn01.github.io/estoque-vendas/

## Licença
MIT
path: E:\Projetos\2 - Estoque e Vendas\README.md
## Deploy (Docker)
`ash
docker build -t app .
docker run -p 8000:8000 app
`
Para GitHub Pages, o frontend esta em docs/ e consome a API via URL configuravel no topo da pagina.
