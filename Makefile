.PHONY: install install-dev test lint format run-api run-cli help

# Default target
help:
	@echo "Comandos disponíveis:"
	@echo "  make install      - Instala dependências de produção"
	@echo "  make install-dev  - Instala dependências + dev tools"
	@echo "  make test         - Roda testes"
	@echo "  make lint         - Verifica código com ruff"
	@echo "  make format       - Formata código com ruff"
	@echo "  make run-api      - Inicia API local (porta 8099)"
	@echo "  make run-cli      - Mostra ajuda do CLI"

install:
	pip install -r requirements.txt
	pip install -e .

install-dev:
	pip install -e ".[dev]"
	pre-commit install || true

test:
	pytest -v

lint:
	ruff check src tests

format:
	ruff format src tests

run-api:
	frelas99 servir

run-cli:
	frelas99 --help

# Quick search examples
search-python:
	frelas99 buscar --q python --categoria web-mobile-e-software --paginas 2

search-landing:
	frelas99 buscar --q "landing page" --max-propostas 10 --saida landing_pages.json

monitor-react:
	frelas99 monitorar --q react --intervalo 300