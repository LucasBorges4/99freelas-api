"""Data models for 99Freelas projects."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl


class Project(BaseModel):
    """Project summary from listing page."""
    id: int | str
    titulo: str
    url: HttpUrl
    categoria: Optional[str] = None
    nivel: Optional[str] = None
    publicado_em: Optional[datetime] = None
    publicado_texto: Optional[str] = None
    tempo_restante: Optional[str] = None
    propostas: Optional[int] = None
    interessados: Optional[int] = None
    descricao: Optional[str] = None
    cliente: Optional[str] = None
    cliente_avaliacoes: Optional[int] = None
    destaque: bool = False
    urgente: bool = False
    exclusivo: bool = False
    flags: list[str] = Field(default_factory=list)


class ProjectDetail(BaseModel):
    """Full project detail from project page."""
    url: HttpUrl
    titulo: Optional[str] = None
    descricao: Optional[str] = None
    publicado: Optional[str] = None
    tempo_restante: Optional[str] = None
    valor_minimo: Optional[str] = None
    info_adicionais: Optional[str] = None
    cliente: Optional[str] = None
    atividades_cliente: Optional[str] = None