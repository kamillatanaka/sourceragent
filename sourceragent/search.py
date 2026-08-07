"""Busca de perfis do LinkedIn via Google Custom Search JSON API (X-ray search).

Usa exclusivamente a API oficial do Google Custom Search — não faz scraping
da página de resultados do Google nem acessa o LinkedIn diretamente.
"""

import requests

from .models import Candidate

GOOGLE_CSE_URL = "https://www.googleapis.com/customsearch/v1"

# A Custom Search JSON API retorna no máximo 10 resultados por chamada e
# não permite `start` além de 91 (ou seja, no máximo ~100 resultados totais).
_MAX_PER_REQUEST = 10
_MAX_START = 91


def search_linkedin_profiles(
    query: str,
    api_key: str,
    cse_id: str,
    max_results: int = 20,
) -> list[Candidate]:
    """Executa a busca X-ray e retorna os perfis do LinkedIn encontrados."""
    candidates: list[Candidate] = []
    start = 1

    while len(candidates) < max_results and start <= _MAX_START:
        num = min(_MAX_PER_REQUEST, max_results - len(candidates))
        params = {
            "key": api_key,
            "cx": cse_id,
            "q": query,
            "start": start,
            "num": num,
        }

        response = requests.get(GOOGLE_CSE_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        items = data.get("items", [])
        if not items:
            break

        for item in items:
            link = item.get("link", "")
            if "linkedin.com/in/" not in link:
                continue
            candidates.append(_parse_item(item))

        start += len(items)

    return candidates[:max_results]


def _parse_item(item: dict) -> Candidate:
    title = item.get("title", "")
    snippet = item.get("snippet", "")
    name, headline = _split_title(title)
    return Candidate(
        url=item.get("link", ""),
        raw_title=title,
        snippet=snippet,
        name=name,
        headline=headline,
    )


def _split_title(title: str) -> tuple[str, str]:
    """Tenta separar nome e headline a partir do título indexado pelo Google.

    Títulos de perfis do LinkedIn seguem tipicamente o formato
    "Nome - Headline - Empresa | LinkedIn".
    """
    text = title
    for suffix in (" | LinkedIn", " - LinkedIn"):
        if text.endswith(suffix):
            text = text[: -len(suffix)]
            break

    parts = [p.strip() for p in text.split(" - ") if p.strip()]
    if len(parts) >= 2:
        return parts[0], " - ".join(parts[1:])
    return text.strip(), ""
