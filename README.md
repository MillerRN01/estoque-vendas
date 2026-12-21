# Estoque & Vendas

<div align="center">

**Sistema de gestão comercial para controle de produtos, movimentações de estoque, vendas e indicadores operacionais.**

[![GitHub Pages](https://img.shields.io/badge/Demo-GitHub%20Pages-173f35?logo=github)](https://millerrn01.github.io/estoque-vendas/)
[![API](https://img.shields.io/badge/API-FastAPI-2f6b57)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.12+-2f6b57?logo=python&logoColor=white)](https://www.python.org/)
[![Testes](https://img.shields.io/badge/Testes-25%20passando-a85f49)](#testes)
[![Licença](https://img.shields.io/badge/Licen%C3%A7a-MIT-c19a4b)](LICENSE)

[Aplicação web](https://millerrn01.github.io/estoque-vendas/) · [Repositório](https://github.com/MillerRN01/estoque-vendas) · [Documentação da API](#executando-a-api)

</div>

---

## Visão do projeto

O **Estoque & Vendas** reúne um backend REST e uma interface de operação em um único repositório. O projeto foi pensado para pequenas operações que precisam acompanhar catálogo, disponibilidade, reposição e desempenho comercial sem depender imediatamente de uma plataforma proprietária.

A interface funciona em modo demonstrativo no GitHub Pages e pode ser conectada a uma instância local ou hospedada da API.

## Principais recursos

| Área | Recursos |
|---|---|
| Produtos | Cadastro, edição, exclusão, SKU, categoria, custo, preço e imagens |
| Estoque | Entradas, saídas, ajustes, histórico e alertas por estoque mínimo |
| Vendas | Registro em lote, baixa automática e vínculo entre itens e produtos |
| Indicadores | Total vendido, vendas registradas, vendas por mês e estoque por categoria |
| Operação | Interface responsiva com cadastro/edição/exclusão de produtos, movimentações e histórico, registro de vendas, busca de catálogo, dados demonstrativos offline e atualização manual |
| Segurança | API Key, JWT, validação de entrada, CORS configurável e proteção contra dados inválidos |

## Interface

A interface utiliza uma direção visual sóbria baseada em verde mineral, papel neutro e detalhes em terracota. O objetivo é comunicar confiabilidade operacional sem depender de efeitos artificiais ou de uma linguagem visual genérica.

- Navegação lateral compacta
- Indicadores comerciais em destaque
- Catálogo com busca e estados de estoque baixo
- Gráficos para acompanhamento mensal e por categoria
- Modal de detalhes do produto com edição, exclusão, movimentações e histórico
- Registro de vendas com múltiplos itens e lista de últimas vendas
- Upload seguro de imagens
- Layout adaptado para desktop e dispositivos móveis

## Tecnologias

- **Backend:** Python, FastAPI, Pydantic, SQLAlchemy
- **Persistência:** SQLite
- **Frontend:** HTML, CSS, JavaScript, Chart.js
- **Autenticação:** PyJWT e API Key
- **Testes:** pytest e TestClient
- **Deploy:** Docker e Render
- **Publicação estática:** GitHub Pages

## Arquitetura

```mermaid
flowchart LR
    A[GitHub Pages] -->|REST| B[FastAPI]
    B --> C[Serviços e regras de negócio]
    C --> D[(SQLite)]
    B --> E[Autenticação JWT / API Key]
    B --> F[Arquivos de imagem]
```

```text
src/
├── api/
│   ├── auth.py       # login e emissão de tokens
│   ├── main.py       # aplicação, middleware e segurança
│   ├── produtos.py   # catálogo e movimentações
│   └── vendas.py     # vendas e relatórios
├── models/
│   └── entities.py   # entidades persistidas
├── database.py       # engine e sessões SQLAlchemy
└── auth.py           # configuração JWT

config/
└── settings.py       # configuração por ambiente

docs/
├── index.html        # interface publicada no GitHub Pages
└── data.json         # dados demonstrativos offline

tests/
├── test_api.py
└── test_health.py
```

## Executando localmente

### Opção recomendada

**Windows:**

```powershell
python iniciar.py
```

O launcher cria o ambiente virtual quando necessário, gera um `.env` com segredos aleatórios caso ele ainda não exista, inicia a API na porta `8001`, exibe as credenciais no terminal e abre a interface em `http://127.0.0.1:8001/ui/`.

### Ambiente manual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn src.api.main:app --host 127.0.0.1 --port 8001 --reload
```

Abra:

- Swagger: [http://localhost:8001/docs](http://localhost:8001/docs)
- Health check: [http://localhost:8001/health](http://localhost:8001/health)
- Interface local: [http://localhost:8001/ui/](http://localhost:8001/ui/) (a API também serve a pasta `docs/`)

> Para o modo publicado no GitHub Pages, configure manualmente a URL da API e a API Key no campo superior. O modo demonstrativo usa `docs/data.json` e as imagens em `docs/data/images/`.

## Configuração

Copie o arquivo de exemplo e substitua todos os valores sensíveis:

```powershell
Copy-Item .env.example .env
```

| Variável | Obrigatória | Descrição |
|---|---:|---|
| `DATABASE_URL` | Não | URL SQLAlchemy; SQLite é usado por padrão |
| `API_KEY` | Recomendado | Chave enviada no header `X-API-Key` |
| `JWT_SECRET` | Sim | Chave JWT com pelo menos 32 caracteres |
| `JWT_EXPIRE_MINUTES` | Não | Validade dos tokens; padrão 60 minutos |
| `ADMIN_USER` | Sim | Usuário administrativo |
| `ADMIN_PASS` | Sim | Senha administrativa forte |
| `CORS_ORIGINS` | Produção | Origens autorizadas, separadas por vírgula |
| `ENVIRONMENT` | Não | `development` ou `production` |
| `DEBUG` | Não | Habilita informações adicionais apenas em desenvolvimento |

Exemplo mínimo seguro:

```dotenv
ENVIRONMENT=development
DEBUG=False
DATABASE_URL=sqlite:///./data/estoque.db
API_KEY=uma-chave-unica-de-producao
JWT_SECRET=uma-chave-jwt-com-pelo-menos-32-caracteres
JWT_EXPIRE_MINUTES=60
ADMIN_USER=administrador
ADMIN_PASS=uma-senha-forte-e-unica
CORS_ORIGINS=http://localhost:8001,http://127.0.0.1:8001
```

## API

Principais grupos de rotas:

| Método | Rota | Finalidade |
|---|---|---|
| `POST` | `/auth/login` | Criar token de acesso |
| `GET` | `/health` | Verificar disponibilidade |
| `GET` / `POST` | `/produtos/` | Listar ou cadastrar produtos |
| `PUT` / `DELETE` | `/produtos/{id}` | Atualizar ou remover produto |
| `POST` | `/produtos/{id}/movimentar` | Registrar entrada, saída ou ajuste |
| `GET` | `/produtos/{id}/movimentacoes` | Consultar histórico de movimentações |
| `POST` | `/produtos/{id}/imagem` | Enviar imagem validada |
| `GET` / `POST` | `/vendas/` | Consultar ou registrar vendas |
| `GET` | `/vendas/previsao/{produto_id}` | Calcular previsão simples |
| `GET` | `/vendas/relatorio/resumo` | Resumo operacional |

Autenticação por API Key:

```text
X-API-Key: sua-chave
```

Autenticação por JWT:

```text
Authorization: Bearer seu-token
```

## Testes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Cobertura atual: **25 testes passando**, incluindo API, autenticação, saúde do serviço, validação de preços e quantidades, proteção de rotas, imagens públicas, CORS, SKU duplicado, movimentações e histórico, atomicidade de vendas, exclusão protegida e upload de imagens.

## Segurança

- Rotas protegidas não entram em modo aberto quando os segredos não existem
- Inicialização falha em produção com configuração insegura
- Credenciais administrativas não possuem fallback conhecido
- Tokens JWT são validados com segredo configurado
- Campos da interface são renderizados sem interpretação direta de HTML
- Preços e quantidades são validados
- Vendas são calculadas com dados do catálogo no servidor
- Uploads limitados a 5 MB e formatos JPEG, PNG e WebP, salvos em `data/images/` e servidos em `/data/images/` (sem exigir credencial, pois `<img>` não envia headers)
- Preflight CORS (`OPTIONS`) liberado antes da verificação de credenciais
- Produto com vendas registradas não pode ser removido (HTTP 409)

Não utilize o SQLite local como banco principal de produção. Para ambientes com concorrência ou persistência distribuída, migre para PostgreSQL e adicione migrations.

## Docker

```powershell
docker build -t estoque-vendas .
docker run --env-file .env -p 8000:8000 estoque-vendas
```

## Deploy

### Render

O arquivo `render.yaml` contém uma definição pronta para o serviço web, incluindo a geração de `API_KEY`, `JWT_SECRET` e `ADMIN_PASS`. Depois do deploy, copie o valor de `API_KEY` no painel do Render (Environment) e informe-o na interface. O plano gratuito hiberna após inatividade (a primeira chamada pode levar alguns segundos) e o SQLite é efêmero: os dados podem ser perdidos em redeploys.

### GitHub Pages

A pasta `docs/` é publicada como site estático — ela **não executa o backend Python**. Para sair da demonstração offline, informe no topo da página a URL pública da API (precisa ser `https://`) e a `API_KEY`, depois clique em **Conectar**. As ações de cadastro, movimentação e venda só funcionam com esse backend acessível.

## Dados

O diretório `data/` contém um conjunto de exemplo para demonstração e inicialização. O dataset de mercado usado pelo projeto é `data/grocery_inventory_sales.csv`.

## Extensões open-source consideradas

- [Anthropic Agent Skills](https://github.com/anthropics/skills)
- [Claude Plugins Official](https://github.com/anthropics/claude-plugins-official)
- [Smolagents](https://huggingface.co/docs/smolagents)
- [Model Context Protocol servers](https://github.com/modelcontextprotocol/servers)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Carbon ERP](https://github.com/crbnos/carbon)
- [0x-agent](referencias/0x-agent/README.md)

## Próximos passos

- Migrar para PostgreSQL e migrations versionadas
- Adicionar RBAC com perfis administrativo e operacional
- Acrescentar testes de carga e concorrência
- Separar frontend em componentes e adicionar build automático
- Adicionar auditoria de acessos/edições (quem alterou o quê)
- Adicionar backup, restauração e monitoramento
- Adicionar análise estática (lint/type-check) ao CI

## Licença

Distribuído sob a licença MIT. Consulte [LICENSE](LICENSE).
