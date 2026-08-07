"""Triagem e ranking de candidatos com a API da Claude.

A avaliação é feita apenas com base nos dados públicos retornados pela busca
(nome, headline e trecho indexado pelo Google) — o agente não visita os
perfis do LinkedIn. Isso é deixado explícito no prompt para que a IA seja
conservadora e sinalize incertezas em vez de inventar informação.
"""

import json

from anthropic import Anthropic

from .models import Candidate

_RANKING_SCHEMA = {
    "type": "object",
    "properties": {
        "rankings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "url": {"type": "string"},
                    "score": {
                        "type": "integer",
                        "description": "Aderência à vaga, de 0 (nenhuma) a 100 (excelente)",
                    },
                    "strengths": {"type": "array", "items": {"type": "string"}},
                    "concerns": {"type": "array", "items": {"type": "string"}},
                    "rationale": {"type": "string"},
                },
                "required": ["url", "score", "strengths", "concerns", "rationale"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["rankings"],
    "additionalProperties": False,
}


def screen_candidates(
    candidates: list[Candidate],
    job_description: str,
    model: str = "claude-opus-5",
) -> list[Candidate]:
    """Rankeia os candidatos por aderência à vaga usando a Claude API.

    Retorna a mesma lista, com `score`/`rationale`/`strengths`/`concerns`
    preenchidos e ordenada da maior para a menor pontuação.
    """
    if not candidates:
        return candidates

    client = Anthropic()

    candidate_payload = [
        {
            "url": c.url,
            "name": c.name,
            "headline": c.headline,
            "snippet": c.snippet,
        }
        for c in candidates
    ]

    prompt = (
        "Você é um recrutador técnico experiente. Avalie a aderência de cada "
        "candidato abaixo à vaga descrita, com base APENAS nas informações "
        "públicas disponíveis (nome, headline e trecho do LinkedIn indexado "
        "pela busca). Essas informações são limitadas — seja conservador e "
        "explícito sobre incertezas na justificativa; não invente experiência "
        "ou skills que não estejam nos dados fornecidos.\n\n"
        f"Vaga:\n{job_description}\n\n"
        "Candidatos (JSON):\n"
        f"{json.dumps(candidate_payload, ensure_ascii=False, indent=2)}\n\n"
        "Para cada candidato, atribua uma pontuação de 0 a 100 de aderência à "
        "vaga, liste pontos fortes e pontos de atenção observáveis a partir "
        "dos dados disponíveis, e escreva uma justificativa breve. Retorne "
        "exatamente um item por URL de candidato fornecido."
    )

    response = client.messages.create(
        model=model,
        max_tokens=8096,
        output_config={"format": {"type": "json_schema", "schema": _RANKING_SCHEMA}},
        messages=[{"role": "user", "content": prompt}],
    )

    text = next(block.text for block in response.content if block.type == "text")
    result = json.loads(text)

    by_url = {c.url: c for c in candidates}
    for ranking in result.get("rankings", []):
        candidate = by_url.get(ranking.get("url"))
        if candidate is None:
            continue
        candidate.score = ranking.get("score")
        candidate.strengths = ranking.get("strengths", [])
        candidate.concerns = ranking.get("concerns", [])
        candidate.rationale = ranking.get("rationale", "")

    candidates.sort(key=lambda c: (c.score is None, -(c.score or 0)))
    return candidates
