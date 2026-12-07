"""HTTP client and HTML parsing for 99Freelas."""
from __future__ import annotations

import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from .models import Project, ProjectDetail

BASE = "https://www.99freelas.com.br"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; freelas99-feed/1.0)",
    "Accept-Language": "pt-BR,pt;q=0.9",
}
DEFAULT_PAUSA = 1.5  # seconds between pages

FILTROS = [
    "q", "order", "categoria", "sub-categorias", "tipos-projeto",
    "data-da-publicacao", "ranking", "niveis-experiencia",
    "projetos-visualizados", "projetos-com-proposta-enviada",
    "projetos-nao-exclusivos",
]


def _txt(el) -> str:
    """Extract and normalize text from a BeautifulSoup element."""
    if not el:
        return ""
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()


def _int(pat: str, s: str) -> Optional[int]:
    """Extract first integer matching pattern from string."""
    m = re.search(pat, s)
    return int(m.group(1)) if m else None


class Freelas99Client:
    """Client for fetching and parsing 99Freelas projects."""

    def __init__(self, pausa: float = DEFAULT_PAUSA, session: Optional[requests.Session] = None):
        self.pausa = pausa
        self.session = session or requests.Session()
        self.session.headers.update(HEADERS)

    def parse_item(self, li) -> Project:
        """Parse a single <li class='result-item'> into a Project."""
        info = _txt(li.select_one("p.information"))
        partes = [p.strip() for p in info.split("|")]

        titulo_a = li.select_one("h1.title a")
        href = titulo_a.get("href", "") if titulo_a else ""
        url = urljoin(BASE, href.split("?")[0])

        ts = li.select_one("b.datetime")
        publicado = None
        if ts and ts.get("cp-datetime", "").isdigit():
            publicado = datetime.fromtimestamp(
                int(ts["cp-datetime"]) / 1000, tz=timezone.utc
            )

        cliente_el = li.select_one("p.client")
        cliente = _txt(cliente_el).replace("Cliente:", "").strip()
        cliente = re.sub(r"\((\d+ avalia\w+|Sem feedback)\)", "", cliente).strip()
        avaliacoes = _int(r"\((\d+) avalia", _txt(cliente_el))

        flags = [
            (f.get("title") or f.get("data-tooltip") or "").strip()
            for f in li.select("div.flags > *")
        ]
        flags = [f for f in flags if f]
        classes = li.get("class", [])

        desc_el = li.select_one("div.description")
        if desc_el:
            for s in desc_el.select("span.read-more, span.read-less, a.more-link, a.less-link"):
                s.decompose()

        return Project(
            id=int(li["data-id"]) if li.get("data-id", "").isdigit() else li.get("data-id", ""),
            titulo=_txt(li.select_one("h1.title")),
            url=url,
            categoria=partes[0] if partes else None,
            nivel=partes[1] if len(partes) > 1 else None,
            publicado_em=publicado,
            publicado_texto=_txt(ts),
            tempo_restante=_txt(li.select_one("b.datetime-restante")) or None,
            propostas=_int(r"Propostas:\s*(\d+)", info),
            interessados=_int(r"Interessados:\s*(\d+)", info),
            descricao=_txt(desc_el),
            cliente=cliente or None,
            cliente_avaliacoes=avaliacoes,
            destaque="destaque" in classes,
            urgente=any("Urgente" in f for f in flags),
            exclusivo=any("Exclusivo" in f for f in flags),
            flags=flags,
        )

    def fetch_page(self, params: dict, page: int = 1) -> tuple[list[Project], Optional[int]]:
        """Fetch a single page of results."""
        p = {k: v for k, v in params.items() if v not in (None, "")}
        p["page"] = page
        r = self.session.get(f"{BASE}/projects", params=p, timeout=30)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        itens = [self.parse_item(li) for li in soup.select("li.result-item")]

        paginas = [
            int(e["data-page"])
            for e in soup.select("[data-page]")
            if e.get("data-page", "").isdigit()
        ]
        ultima = max(paginas) if paginas else None
        return itens, ultima

    def search(
        self,
        params: dict,
        max_pages: int = 1,
        max_propostas: Optional[int] = None,
    ) -> list[Project]:
        """Search projects across multiple pages with deduplication."""
        todos: list[Project] = []
        vistos: set = set()

        for page in range(1, max_pages + 1):
            itens, ultima = self.fetch_page(params, page)
            for it in itens:
                if it.id not in vistos:
                    vistos.add(it.id)
                    todos.append(it)

            if not itens or (ultima and page >= ultima):
                break
            time.sleep(self.pausa)

        if max_propostas is not None:
            todos = [p for p in todos if (p.propostas or 0) <= max_propostas]

        return todos

    def get_detail(self, slug_ou_url: str) -> ProjectDetail:
        """Fetch full project detail page."""
        url = slug_ou_url if slug_ou_url.startswith("http") else f"{BASE}/project/{slug_ou_url.strip('/')}"
        r = self.session.get(url, timeout=30)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        return ProjectDetail(
            url=url,
            titulo=_txt(soup.select_one(".nomeProjeto")),
            descricao=_txt(soup.select_one(".project-description")),
            publicado=_txt(soup.select_one(".data-hora")),
            tempo_restante=_txt(soup.select_one(".datetime-restante")) or None,
            valor_minimo=_txt(soup.select_one(".valor-minimo")) or None,
            info_adicionais=_txt(soup.select_one(".info-adicionais")) or None,
            cliente=_txt(soup.select_one(".info-usuario-nome")) or None,
            atividades_cliente=_txt(soup.select_one(".container-atividades-cliente")) or None,
        )

    def monitor(
        self,
        params: dict,
        max_pages: int = 1,
        intervalo: int = 300,
        estado_path: Path = Path("vistos.json"),
        webhook: Optional[str] = None,
    ) -> None:
        """Monitor for new projects continuously."""
        vistos = set()
        if estado_path.exists():
            import json
            vistos = set(json.loads(estado_path.read_text()))

        primeira = not vistos

        while True:
            try:
                novos = [
                    p for p in self.search(params, max_pages)
                    if p.id not in vistos
                ]
                for p in novos:
                    vistos.add(p.id)
                    if not primeira:
                        print(p.model_dump_json(ensure_ascii=False), flush=True)
                        if webhook:
                            self.session.post(webhook, json=p.model_dump(), timeout=15)

                estado_path.write_text(json.dumps(sorted(vistos), ensure_ascii=False))
                if primeira:
                    print(f"{len(vistos)} projetos registrados; avisarei só dos novos.")
                    primeira = False

            except Exception as e:
                print(f"erro: {e}")

            time.sleep(max(intervalo, 60))