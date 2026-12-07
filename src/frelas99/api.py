"""FastAPI server for 99Freelas projects."""
from __future__ import annotations

from typing import Optional
from fastapi import FastAPI, Query, HTTPException, Depends
from pydantic import BaseModel

from .client import Freelas99Client, FILTROS
from .models import Project, ProjectDetail

app = FastAPI(
    title="99Freelas API",
    version="0.1.0",
    description="JSON API for 99freelas.com.br projects (scraper-based)",
)

client = Freelas99Client()


class Filters(BaseModel):
    q: Optional[str] = Query(None, description="Palavra-chave")
    order: Optional[str] = Query(None, description="Ordenação (ex.: mais-recentes)")
    categoria: Optional[str] = Query(None, description="Slug da categoria (ex.: web-mobile-e-software)")
    sub_categorias: Optional[str] = Query(None, alias="sub-categorias")
    tipos_projeto: Optional[str] = Query(None, alias="tipos-projeto")
    data_da_publicacao: Optional[str] = Query(None, alias="data-da-publicacao")
    ranking: Optional[str] = None
    niveis_experiencia: Optional[str] = Query(None, alias="niveis-experiencia")
    projetos_nao_exclusivos: Optional[str] = Query(None, alias="projetos-nao-exclusivos")

    def to_params(self) -> dict:
        return {k: v for k, v in self.model_dump(by_alias=True).items() if v not in (None, "")}


@app.get("/meta/filters")
async def meta_filters():
    """Available filter parameters."""
    return {
        "filters": FILTROS,
        "examples": {
            "categoria": "web-mobile-e-software, design-multimidia, marketing-vendas",
            "order": "mais-recentes, menor-preco, maior-preco",
        },
    }


@app.get("/projects", response_model=list[Project])
async def list_projects(
    f: Filters = Depends(),
    page: int = Query(1, ge=1, description="Número da página"),
):
    """List projects from a single page."""
    itens, ultima = client.fetch_page(f.to_params(), page)
    return itens


@app.get("/projects/all", response_model=list[Project])
async def list_all_projects(
    f: Filters = Depends(),
    max_pages: int = Query(3, ge=1, le=50, description="Máximo de páginas"),
    max_propostas: Optional[int] = Query(None, description="Filtrar por máximo de propostas"),
):
    """Fetch multiple pages and return deduplicated results."""
    return client.search(f.to_params(), max_pages=max_pages, max_propostas=max_propostas)


@app.get("/project/{slug_or_url:path}", response_model=ProjectDetail)
async def get_project(slug_or_url: str):
    """Get full project detail by slug or full URL."""
    try:
        return client.get_detail(slug_or_url)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("frelas99.api:app", host="127.0.0.1", port=8099, reload=True)