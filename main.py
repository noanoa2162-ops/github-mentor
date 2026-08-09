from __future__ import annotations

import argparse

from dotenv import load_dotenv

from agent import run_agent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find one beginner-friendly issue in a public GitHub repository."
    )
    parser.add_argument("repository", help="Repository in owner/name form or a GitHub URL")
    return parser


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        recommendation = run_agent(args.repository)
    except ValueError as error:
        parser.error(str(error))
    except Exception as error:
        raise SystemExit(f"GitHub Mentor failed: {error}") from error

    print(recommendation)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
