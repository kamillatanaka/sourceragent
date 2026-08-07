"""Estruturas de dados usadas pelo agente."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Candidate:
    """Um candidato encontrado via busca X-ray, com dados públicos limitados
    (o que o Google indexou da página pública do LinkedIn) e, opcionalmente,
    o resultado da triagem feita pela IA.
    """

    url: str
    raw_title: str
    snippet: str
    name: Optional[str] = None
    headline: Optional[str] = None

    score: Optional[int] = None
    rationale: Optional[str] = None
    strengths: list[str] = field(default_factory=list)
    concerns: list[str] = field(default_factory=list)
