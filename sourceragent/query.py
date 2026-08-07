"""Construção de queries de Google X-ray search para encontrar perfis do LinkedIn.

'X-ray search' é a técnica de recrutamento de usar operadores de busca do
Google (como `site:`) para encontrar páginas públicas indexadas de um site
específico — aqui, perfis públicos do LinkedIn — sem precisar acessar o
LinkedIn diretamente.
"""

from typing import Optional


def build_xray_query(
    title: Optional[list[str]] = None,
    skills: Optional[list[str]] = None,
    location: Optional[str] = None,
    exclude: Optional[list[str]] = None,
    keywords: Optional[list[str]] = None,
    raw_query: Optional[str] = None,
) -> str:
    """Monta uma query de busca no estilo X-ray para perfis do LinkedIn.

    Se `raw_query` for informado, ele é usado como está (permite controle
    total sobre a query, incluindo operadores avançados do Google).
    """
    if raw_query:
        return raw_query

    parts = ["site:linkedin.com/in"]

    if title:
        alternatives = " OR ".join(f'"{t}"' for t in title)
        parts.append(f"({alternatives})")

    for skill in skills or []:
        parts.append(f'"{skill}"')

    if location:
        parts.append(f'"{location}"')

    for keyword in keywords or []:
        parts.append(f'"{keyword}"')

    for term in exclude or []:
        parts.append(f'-"{term}"')

    return " ".join(parts)
