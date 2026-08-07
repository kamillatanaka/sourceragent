"""Formatação e exportação dos resultados."""

import csv
import json

from .models import Candidate


def print_table(candidates: list[Candidate]) -> None:
    if not candidates:
        print("Nenhum candidato encontrado.")
        return

    for i, c in enumerate(candidates, start=1):
        score = str(c.score) if c.score is not None else "-"
        name = c.name or "(nome não identificado)"
        headline = c.headline or c.raw_title
        print(f"{i}. [{score}] {name} — {headline}")
        print(f"   {c.url}")
        if c.rationale:
            print(f"   Justificativa: {c.rationale}")
        if c.strengths:
            print(f"   Pontos fortes: {', '.join(c.strengths)}")
        if c.concerns:
            print(f"   Pontos de atenção: {', '.join(c.concerns)}")
        print()


def write_csv(candidates: list[Candidate], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["score", "name", "headline", "url", "rationale", "strengths", "concerns"]
        )
        for c in candidates:
            writer.writerow(
                [
                    c.score if c.score is not None else "",
                    c.name or "",
                    c.headline or "",
                    c.url,
                    c.rationale or "",
                    "; ".join(c.strengths),
                    "; ".join(c.concerns),
                ]
            )


def write_json(candidates: list[Candidate], path: str) -> None:
    data = [
        {
            "url": c.url,
            "name": c.name,
            "headline": c.headline,
            "score": c.score,
            "rationale": c.rationale,
            "strengths": c.strengths,
            "concerns": c.concerns,
        }
        for c in candidates
    ]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
