# 2 - Estoque e Vendas

Sistema de gestao de estoque e vendas com agentes de IA, previsao de demanda, reabastecimento e relatorios.

## Objetivo de aprendizagem
Construir um sistema profissional de estoque e vendas em Python, integrando agentes de IA (multi-agent), previsao de demanda, regras de reabastecimento e dashboard.

## Stack principal
- Python 3.12+
- FastAPI (API REST)
- SQLAlchemy + SQLite/MySQL (persistencia)
- Pydantic (validacao)
- Pandas / NumPy (dados)
- Scikit-learn / Prophet (previsao de demanda)
- Streamlit (dashboard operacional)
- Uvicorn (servidor ASGI)
- Ollama (LLM local para agentes)
- Pytest + Playwright (testes)

## Agentes e MCPs recomendados (open source)
- EsraaKamel11/Multi-Agent-Sales-Inventory-System (smolagents: orchestrator, inventory, quoting, sales, advisor)
- Jagannath-K/agentic-inventory-management (Streamlit + multi-agente)
- ShreyasThakur11/walmart-agentic-ai (pipeline deterministico + chatbot)
- Adam-Zeidan-git/0x-agent (AutoClose: leitura PDF/CSV/Excel, ferramentas de estoque)
- TawfiqMohammed/Superstore-AI-Agent (forecast + reorder)
- mcp-pandas (analise de vendas/estoque)
- skills: python-testing-patterns, async-python-patterns, api-and-interface-design

## APIs e funcoes principais
### API REST (FastAPI)
- POST /produtos - cadastrar produto
- GET /produtos - listar produtos
- PUT /produtos/{id} - atualizar produto
- DELETE /produtos/{id} - remover produto
- POST /vendas - registrar venda (baixa estoque)
- GET /vendas - listar vendas
- GET /estoque/baixo - itens abaixo do minimo
- GET /previsao/{produto_id} - previsao de demanda
- POST /reabastecimento/sugestao - sugestao de pedido
- GET /relatorios/vendas - relatorio de vendas
- GET /relatorios/estoque - relatorio de estoque

### Agentes (funcoes)
- InventoryAgent: monitorar estoque, atualizar quantidades, alertas
- SalesAgent: processar vendas, calcular totais, aplicar descontos
- ForecastAgent: prever demanda futura (media movel / ML)
- ReorderAgent: decidir reabastecimento (EOQ, safety stock)
- AdvisorAgent: recomendacoes de negocio

### Banco de dados (modelos)
- Produto (id, nome, sku, categoria, preco, custo, estoque_minimo)
- Venda (id, data, cliente, total)
- ItemVenda (venda_id, produto_id, quantidade, preco_unit)
- MovimentacaoEstoque (id, produto_id, tipo, quantidade, data)
- Fornecedor (id, nome, contato, prazo_entrega)

## Estrutura de pastas
src/
  api/        # rotas FastAPI
  models/     # modelos SQLAlchemy
  services/   # regras de negocio
  agents/     # agentes de IA
  mcp/        # servidores MCP locais
tests/        # pytest
docs/         # documentacao
data/         # dados de exemplo (CSV)
config/       # configuracoes
scripts/      # scripts auxiliares

## Como iniciar
1. Criar venv: python -m venv .venv
2. Ativar: .venv\Scripts\activate
3. Instalar: pip install -r requirements.txt
4. Rodar API: uvicorn src.api.main:app --reload
5. Rodar dashboard: streamlit run src/dashboard.py
path: E:\Projetos\2 - Estoque e Vendas\README.md
## Seguranca
- Segredos via variaveis de ambiente (.env, nunca commitado).
- CORS configuravel via CORS_ORIGINS.
- API key opcional via header X-API-Key (API_KEY).
- Validacao de entrada com Pydantic.
- .gitignore exclui .env, venv, referencias e bancos locais.

## Links
- Repositorio: https://github.com/MillerRN01/estoque-vendas
- GitHub Pages: https://millerrn01.github.io/estoque-vendas/
