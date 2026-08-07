"""Interface de linha de comando do agente de recrutamento."""

import argparse
import sys
from typing import Optional

from . import output
from .config import load_config
from .query import build_xray_query
from .screening import screen_candidates
from .search import search_linkedin_profiles


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sourceragent",
        description=(
            "Agente de recrutamento: busca perfis públicos do LinkedIn via "
            "Google X-ray search (site:linkedin.com/in ...) e, opcionalmente, "
            "faz triagem/ranking dos candidatos com IA (Claude)."
        ),
    )

    search_group = parser.add_argument_group("busca")
    search_group.add_argument(
        "--title",
        action="append",
        default=[],
        metavar="CARGO",
        help="Cargo/título desejado (pode repetir para incluir variações, ex: "
        "--title 'Engenheiro Backend' --title 'Backend Engineer')",
    )
    search_group.add_argument(
        "--skills", metavar="S1,S2,...", help="Skills obrigatórias, separadas por vírgula"
    )
    search_group.add_argument("--location", metavar="LOCAL", help="Localização do candidato")
    search_group.add_argument(
        "--keywords",
        metavar="K1,K2,...",
        help="Palavras-chave adicionais, separadas por vírgula",
    )
    search_group.add_argument(
        "--exclude", metavar="T1,T2,...", help="Termos a excluir, separados por vírgula"
    )
    search_group.add_argument(
        "--raw-query",
        metavar="QUERY",
        help="Usar uma query de busca customizada, ignorando os demais filtros de busca",
    )
    search_group.add_argument(
        "--max-results",
        type=int,
        default=20,
        help="Número máximo de perfis a buscar (padrão: 20)",
    )

    screening_group = parser.add_argument_group("triagem com IA")
    screening_group.add_argument(
        "--rank",
        action="store_true",
        help="Rankear os candidatos encontrados por aderência à vaga, usando a Claude API",
    )
    screening_group.add_argument(
        "--job-description",
        metavar="ARQUIVO",
        help="Caminho para um arquivo de texto com a descrição da vaga (necessário com --rank)",
    )
    screening_group.add_argument(
        "--model",
        metavar="MODELO",
        default=None,
        help="Modelo Claude a usar na triagem (padrão: claude-opus-5, ou $ANTHROPIC_MODEL)",
    )

    output_group = parser.add_argument_group("saída")
    output_group.add_argument(
        "--output",
        choices=["table", "csv", "json"],
        default="table",
        help="Formato de saída (padrão: table)",
    )
    output_group.add_argument(
        "--output-file",
        metavar="ARQUIVO",
        help="Caminho do arquivo de saída (obrigatório para --output csv ou json)",
    )

    return parser


def _split_csv(value: Optional[str]) -> Optional[list[str]]:
    if not value:
        return None
    return [v.strip() for v in value.split(",") if v.strip()]


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.rank and not args.job_description:
        parser.error("--rank requer --job-description <arquivo>")
    if args.output in ("csv", "json") and not args.output_file:
        parser.error(f"--output {args.output} requer --output-file <caminho>")

    config = load_config()

    query = build_xray_query(
        title=args.title or None,
        skills=_split_csv(args.skills),
        location=args.location,
        exclude=_split_csv(args.exclude),
        keywords=_split_csv(args.keywords),
        raw_query=args.raw_query,
    )
    print(f"Query de busca: {query}", file=sys.stderr)

    candidates = search_linkedin_profiles(
        query=query,
        api_key=config.google_api_key,
        cse_id=config.google_cse_id,
        max_results=args.max_results,
    )
    print(f"{len(candidates)} perfis encontrados.", file=sys.stderr)

    if args.rank:
        with open(args.job_description, encoding="utf-8") as f:
            job_description = f.read()
        model = args.model or config.anthropic_model
        print(f"Rankeando candidatos com {model}...", file=sys.stderr)
        candidates = screen_candidates(candidates, job_description, model=model)

    if args.output == "table":
        output.print_table(candidates)
    elif args.output == "csv":
        output.write_csv(candidates, args.output_file)
        print(f"Resultados salvos em {args.output_file}", file=sys.stderr)
    elif args.output == "json":
        output.write_json(candidates, args.output_file)
        print(f"Resultados salvos em {args.output_file}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
