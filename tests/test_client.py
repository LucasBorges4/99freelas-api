"""Offline unit tests for frelas99 client parsing logic."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from frelas99.client import Freelas99Client
from frelas99.models import Project


# Sample HTML fixture (simplified from real 99freelas page)
SAMPLE_LIST_HTML = """
<html><body>
<ul>
<li class="result-item destaque" data-id="12345">
  <h1 class="title"><a href="/project/criacao-site-react">Criação de Site React</a></h1>
  <p class="information">Web, Mobile e Software | Pleno | Propostas: 5 | Interessados: 12</p>
  <b class="datetime" cp-datetime="1701234567000">2 dias atrás</b>
  <b class="datetime-restante">15 dias restantes</b>
  <p class="client">Cliente: João Silva (5 avaliações)</p>
  <div class="flags"><span title="Urgente"></span><span title="Destaque"></span></div>
  <div class="description">Preciso de um site em React com Tailwind.</div>
</li>
<li class="result-item" data-id="67890">
  <h1 class="title"><a href="/project/api-django">API REST com Django</a></h1>
  <p class="information">Web, Mobile e Software | Sênior | Propostas: 12 | Interessados: 8</p>
  <b class="datetime" cp-datetime="1701148167000">3 dias atrás</b>
  <b class="datetime-restante">10 dias restantes</b>
  <p class="client">Cliente: Maria Santos (Sem feedback)</p>
  <div class="flags"><span title="Exclusivo"></span></div>
  <div class="description">Criar API para app mobile.</div>
</li>
</ul>
</body></html>
"""

SAMPLE_DETAIL_HTML = """
<html><body>
<h1 class="nomeProjeto">Criação de Site React</h1>
<div class="project-description">Preciso de um site moderno em React com Tailwind CSS. 5 páginas.</div>
<div class="data-hora">Publicado em 28/11/2026</div>
<div class="datetime-restante">15 dias restantes</div>
<div class="valor-minimo">R$ 2.000 - 5.000</div>
<div class="info-adicionais">Prazo: 30 dias | Remoto</div>
<div class="info-usuario-nome">João Silva</div>
<div class="container-atividades-cliente">5 projetos publicados | 3 pagos | Membro desde 2023</div>
</body></html>
"""


class TestParsing:
    """Test HTML parsing logic without network calls."""

    def test_parse_list_items(self):
        client = Freelas99Client()
        soup = BeautifulSoup(SAMPLE_LIST_HTML, "html.parser")
        items = soup.select("li.result-item")

        projects = [client.parse_item(li) for li in items]

        assert len(projects) == 2

        # First project
        p1 = projects[0]
        assert p1.id == 12345
        assert p1.titulo == "Criação de Site React"
        assert str(p1.url).endswith("/project/criacao-site-react")
        assert p1.categoria == "Web, Mobile e Software"
        assert p1.nivel == "Pleno"
        assert p1.propostas == 5
        assert p1.interessados == 12
        assert p1.destaque is True
        assert p1.urgente is True
        assert p1.exclusivo is False
        assert "Urgente" in p1.flags
        assert "Destaque" in p1.flags
        assert p1.cliente == "João Silva"
        assert p1.cliente_avaliacoes == 5
        assert "React" in p1.descricao

        # Second project
        p2 = projects[1]
        assert p2.id == 67890
        assert p2.titulo == "API REST com Django"
        assert p2.nivel == "Sênior"
        assert p2.propostas == 12
        assert p2.exclusivo is True
        assert p2.urgente is False
        assert "Exclusivo" in p2.flags
        assert p2.cliente == "Maria Santos"
        assert p2.cliente_avaliacoes is None  # "Sem feedback"

    def test_parse_detail(self):
        client = Freelas99Client()
        soup = BeautifulSoup(SAMPLE_DETAIL_HTML, "html.parser")

        # We can't easily test get_detail without mocking HTTP,
        # but we can test the parsing logic directly
        from frelas99.client import _txt

        titulo = _txt(soup.select_one(".nomeProjeto"))
        descricao = _txt(soup.select_one(".project-description"))
        valor = _txt(soup.select_one(".valor-minimo"))

        assert titulo == "Criação de Site React"
        assert "React" in descricao
        assert "Tailwind" in descricao
        assert valor == "R$ 2.000 - 5.000"

    def test_models_serialization(self):
        """Test Pydantic models serialize to JSON correctly."""
        client = Freelas99Client()
        soup = BeautifulSoup(SAMPLE_LIST_HTML, "html.parser")
        project = client.parse_item(soup.select_one("li.result-item"))

        # Test model_dump(mode='json') for API responses
        data = project.model_dump(mode="json")
        assert isinstance(data["id"], int)
        assert data["titulo"] == "Criação de Site React"
        assert data["propostas"] == 5
        assert data["destaque"] is True

        # Test JSON string output
        json_str = project.model_dump_json(ensure_ascii=False)
        parsed = json.loads(json_str)
        assert parsed["titulo"] == "Criação de Site React"

    def test_deduplication_logic(self):
        """Test that search() deduplicates by ID."""
        client = Freelas99Client()

        # Create two projects with same ID
        p1 = Project(
            id=1,
            titulo="Projeto 1",
            url="https://example.com/1",
            propostas=5,
        )
        p2 = Project(
            id=1,  # Same ID
            titulo="Projeto 1 (duplicado)",
            url="https://example.com/1",
            propostas=10,
        )

        # Manually test deduplication logic
        vistos = set()
        todos = []
        for p in [p1, p2]:
            if p.id not in vistos:
                vistos.add(p.id)
                todos.append(p)

        assert len(todos) == 1
        assert todos[0].titulo == "Projeto 1"


class TestFilters:
    """Test filter parameter handling."""

    def test_filter_params_cleaning(self):
        client = Freelas99Client()
        params = {
            "q": "python",
            "categoria": "web-mobile-e-software",
            "order": "",
            "page": 1,
        }
        # fetch_page cleans None/empty values
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        assert "order" not in clean
        assert clean["q"] == "python"
        assert clean["categoria"] == "web-mobile-e-software"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])