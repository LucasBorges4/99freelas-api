"""CLI commands for 99Freelas scraper."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from .client import Freelas99Client, FILTROS
from .models import Project

app = typer.Typer(
    name="frelas99",
    help="99Freelas -> JSON (buscar, monitorar, servir)",
    rich_markup_mode="rich",
    no_args_is_help=True,
)
console = Console()
client = Freelas99Client()


def _build_params(ctx: typer.Context) -> dict:
    """Build params dict from CLI context."""
    return {k: v for k, v in ctx.params.items() if k in FILTROS and v not in (None, "")}


@app.command()
def buscar(
    ctx: typer.Context,
    q: Optional[str] = typer.Option(None, "--q", help="Palavra-chave"),
    order: Optional[str] = typer.Option(None, "--order", help="Ordenação (ex.: mais-recentes)"),
    categoria: Optional[str] = typer.Option(None, "--categoria", help="Slug da categoria (ex.: web-mobile-e-software)"),
    sub_categorias: Optional[str] = typer.Option(None, "--sub-categorias", help="Subcategorias"),
    tipos_projeto: Optional[str] = typer.Option(None, "--tipos-projeto", help="Tipos de projeto"),
    data_da_publicacao: Optional[str] = typer.Option(None, "--data-da-publicacao", help="Período de publicação"),
    ranking: Optional[str] = typer.Option(None, "--ranking", help="Ranking"),
    niveis_experiencia: Optional[str] = typer.Option(None, "--niveis-experiencia", help="Níveis de experiência"),
    projetos_nao_exclusivos: Optional[str] = typer.Option(None, "--projetos-nao-exclusivos", help="Só não exclusivos"),
    paginas: int = typer.Option(1, "--paginas", "-p", help="Número de páginas"),
    max_propostas: Optional[int] = typer.Option(None, "--max-propostas", help="Filtrar por máximo de propostas"),
    saida: Optional[Path] = typer.Option(None, "--saida", "-o", help="Arquivo JSON de saída"),
):
    """Buscar projetos e exibir/salvar JSON."""
    params = _build_params(ctx)
    dados = client.search(params, max_pages=paginas, max_propostas=max_propostas)

    if saida:
        saida.write_text(
            json.dumps([p.model_dump(mode="json") for p in dados], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        console.print(f"[green]{len(dados)} projetos salvos em {saida}[/green]")
    else:
        console.print_json(
            json.dumps([p.model_dump(mode="json") for p in dados], ensure_ascii=False, indent=2)
        )


@app.command()
def monitorar(
    ctx: typer.Context,
    q: Optional[str] = typer.Option(None, "--q", help="Palavra-chave"),
    order: Optional[str] = typer.Option(None, "--order", help="Ordenação (ex.: mais-recentes)"),
    categoria: Optional[str] = typer.Option(None, "--categoria", help="Slug da categoria (ex.: web-mobile-e-software)"),
    sub_categorias: Optional[str] = typer.Option(None, "--sub-categorias", help="Subcategorias"),
    tipos_projeto: Optional[str] = typer.Option(None, "--tipos-projeto", help="Tipos de projeto"),
    data_da_publicacao: Optional[str] = typer.Option(None, "--data-da-publicacao", help="Período de publicação"),
    ranking: Optional[str] = typer.Option(None, "--ranking", help="Ranking"),
    niveis_experiencia: Optional[str] = typer.Option(None, "--niveis-experiencia", help="Níveis de experiência"),
    projetos_nao_exclusivos: Optional[str] = typer.Option(None, "--projetos-nao-exclusivos", help="Só não exclusivos"),
    paginas: int = typer.Option(1, "--paginas", "-p", help="Páginas por verificação"),
    intervalo: int = typer.Option(300, "--intervalo", "-i", help="Intervalo em segundos (mín. 60)"),
    estado: Path = typer.Option(Path("vistos.json"), "--estado", "-e", help="Arquivo de estado"),
    webhook: Optional[str] = typer.Option(None, "--webhook", help="URL para POST de novos projetos"),
):
    """Monitorar novos projetos continuamente."""
    params = _build_params(ctx)
    if not params.get("order"):
        params["order"] = "mais-recentes"

    console.print(f"[yellow]Monitorando a cada {intervalo}s (Ctrl+C para sair)[/yellow]")
    try:
        client.monitor(params, max_pages=paginas, intervalo=intervalo, estado_path=estado, webhook=webhook)
    except KeyboardInterrupt:
        console.print("\n[red]Interrompido pelo usuário[/red]")


@app.command()
def servir(
    porta: int = typer.Option(8099, "--porta", "-p", help="Porta do servidor"),
    host: str = typer.Option("127.0.0.1", "--host", help="Host do servidor"),
):
    """Iniciar API local (FastAPI)."""
    import uvicorn
    console.print(f"[green]API em http://{host}:{porta}/projects[/green]")
    console.print(f"[green]Docs em http://{host}:{porta}/docs[/green]")
    uvicorn.run("frelas99.api:app", host=host, port=porta, reload=True)


@app.command()
def detalhe(
    slug_ou_url: str = typer.Argument(..., help="Slug ou URL completa do projeto"),
    saida: Optional[Path] = typer.Option(None, "--saida", "-o", help="Arquivo JSON de saída"),
):
    """Buscar detalhes completos de um projeto."""
    detalhe = client.get_detail(slug_ou_url)
    data = detalhe.model_dump(mode="json")

    if saida:
        saida.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        console.print(f"[green]Detalhes salvos em {saida}[/green]")
    else:
        console.print_json(json.dumps(data, ensure_ascii=False, indent=2))


@app.command()
def categorias():
    """Listar categorias conhecidas (extraídas do site)."""
    cats = {
        "web-mobile-e-software": "Web, Mobile e Software",
        "design-multimidia": "Design e Multimídia",
        "marketing-vendas": "Marketing e Vendas",
        "traducao-idiomas": "Tradução e Idiomas",
        "suporte-administrativo": "Suporte Administrativo",
        "financas-contabilidade": "Finanças e Contabilidade",
        "engenharia-arquitetura": "Engenharia e Arquitetura",
        "redacao-conteudo": "Redação e Conteúdo",
        "audio-video": "Áudio e Vídeo",
        "outros": "Outros",
    }
    table = Table(title="Categorias do 99Freelas")
    table.add_column("Slug", style="cyan")
    table.add_column("Nome", style="white")
    for slug, nome in cats.items():
        table.add_row(slug, nome)
    console.print(table)


if __name__ == "__main__":
    app()