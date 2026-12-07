# 99Freelas API

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Scraper não-oficial** do 99Freelas.com.br → JSON estruturado.
> CLI, Monitor contínuo e API local (FastAPI).

## 🚀 Instalação

```bash
# Clone e entre no diretório
git clone <repo>
cd 99freelas-api

# Crie venv e instale
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Instale o pacote em modo editável
pip install -e .
```

## 📖 Uso

### CLI

```bash
# Buscar projetos (JSON no stdout)
frelas99 buscar --q python --categoria web-mobile-e-software --paginas 3

# Filtrar por máximo de propostas
frelas99 buscar --q "landing page" --max-propostas 5 --saida projetos.json

# Monitorar continuamente (avisa só novos)
frelas99 monitorar --q "react" --intervalo 300 --webhook https://seu-n8n/webhook

# Ver detalhes de um projeto
frelas99 detalhe "https://www.99freelas.com.br/project/criacao-de-site-react"

# Listar categorias conhecidas
frelas99 categorias
```

### API Local (FastAPI)

```bash
# Inicia servidor
frelas99 servir --porta 8099

# Endpoints:
# GET /projects?q=python&categoria=web-mobile-e-software&page=1
# GET /projects/all?q=python&max_pages=5
# GET /project/<slug-ou-url-completa>
# GET /meta/filters
```

Acesse a documentação interativa: http://localhost:8099/docs

### Como biblioteca

```python
from frelas99 import Freelas99Client

client = Freelas99Client()

# Busca simples
projetos = client.search({"q": "python", "categoria": "web-mobile-e-software"}, max_pages=2)

# Detalhe completo
detalhe = client.get_detail("criacao-de-site-react")

# Monitoramento
client.monitor({"q": "django"}, max_pages=1, intervalo=600)
```

## 📦 Estrutura do Projeto

```
99freelas-api/
├── src/
│   └── frelas99/
│       ├── __init__.py      # Exports públicos
│       ├── models.py        # Modelos Pydantic (Project, ProjectDetail)
│       ├── client.py        # Cliente HTTP + parsing HTML
│       ├── api.py           # FastAPI server
│       └── cli.py           # CLI com Typer
├── tests/
│   └── test_client.py       # Testes unitários (offline)
├── scripts/
│   └── export_categorias.py # Utilitários extras
├── docs/
│   └── architecture.md      # Documentação técnica
├── pyproject.toml           # Config moderno (build, ruff, pytest)
├── requirements.txt         # Dependências
├── Makefile                 # Comandos comuns
└── README.md
```

## 🔧 Filtros Disponíveis

| Parâmetro | Descrição | Exemplo |
|-----------|-----------|---------|
| `q` | Palavra-chave | `python`, `landing page` |
| `order` | Ordenação | `mais-recentes`, `menor-preco`, `maior-preco` |
| `categoria` | Slug da categoria | `web-mobile-e-software` |
| `sub-categorias` | Subcategorias | `backend`, `frontend` |
| `tipos-projeto` | Tipo | `fixo`, `hora` |
| `data-da-publicacao` | Período | `hoje`, `semana`, `mes` |
| `ranking` | Ranking do freelancer | `1`, `2`, `3` |
| `niveis-experiencia` | Nível | `junior`, `pleno`, `senior` |
| `projetos-nao-exclusivos` | Só não exclusivos | `true` |

## ⚠️ Cuidados

- **Seja gentil**: o script espera 1.5s entre páginas (`PAUSA`). Não reduza.
- **Sem login**: o feed é público, funciona sem autenticação.
- **Frágil**: seletores CSS podem mudar se o site atualizar layout.
- **Termos de uso**: verifique os Termos do 99Freelas antes de uso comercial.
- **Rate limiting**: intervalos < 60s no monitor podem causar bloqueio.

## 🧪 Testes

```bash
# Instale deps de dev
pip install -e ".[dev]"

# Rode testes
pytest -v
```

## 📄 Licença

MIT — use por sua conta e risco. Não afiliado ao 99Freelas.