"""Carregamento de configuração via variáveis de ambiente."""

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


@dataclass
class Config:
    google_api_key: str
    google_cse_id: str
    anthropic_model: str = "claude-opus-5"


def load_config() -> Config:
    google_api_key = os.environ.get("GOOGLE_API_KEY")
    google_cse_id = os.environ.get("GOOGLE_CSE_ID")

    missing = []
    if not google_api_key:
        missing.append("GOOGLE_API_KEY")
    if not google_cse_id:
        missing.append("GOOGLE_CSE_ID")

    if missing:
        raise SystemExit(
            "Variáveis de ambiente ausentes: " + ", ".join(missing) + "\n\n"
            "Este agente usa a API oficial do Google Custom Search para fazer "
            "'X-ray search' (site:linkedin.com/in ...) — ele não acessa nem "
            "faz scraping do LinkedIn diretamente.\n\n"
            "Configure:\n"
            "  1. Um Programmable Search Engine em "
            "https://programmablesearchengine.google.com/ "
            "(ative 'Search the entire web')\n"
            "  2. Uma API key em "
            "https://developers.google.com/custom-search/v1/introduction\n\n"
            "Veja o README.md para instruções detalhadas."
        )

    return Config(
        google_api_key=google_api_key,
        google_cse_id=google_cse_id,
        anthropic_model=os.environ.get("ANTHROPIC_MODEL", "claude-opus-5"),
    )
