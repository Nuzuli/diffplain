"""Command-line interface for diffplain."""

from __future__ import annotations

import argparse
import json
import sys

from diffplain import __version__
from diffplain.core import analyze, render


def _read(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="diffplain",
        description="Explain the difference between two text files in plain "
        "language: what was added, removed or changed, and how similar "
        "they still are. English/Indonesian reports, --json output.",
    )
    parser.add_argument("old", help="old file (or - for stdin)")
    parser.add_argument("new", help="new file (or - for stdin)")
    parser.add_argument(
        "--lang",
        choices=["en", "id"],
        default="en",
        help="report language: en (default) or id (Bahasa Indonesia)",
    )
    parser.add_argument("--json", action="store_true", help="output JSON instead of text")
    parser.add_argument(
        "--full", action="store_true", help="show every change block (default: first 20)"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 when the texts differ (CI-friendly), 0 when identical",
    )
    parser.add_argument("--version", action="version", version=f"diffplain {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.old == "-" and args.new == "-":
        print("diffplain: only one side can be stdin (-)", file=sys.stderr)
        return 2
    try:
        old_text = _read(args.old)
        new_text = _read(args.new)
    except OSError as exc:
        print(f"diffplain: {exc}", file=sys.stderr)
        return 2

    report = analyze(old_text, new_text)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(render(report, lang=args.lang, max_blocks=0 if args.full else 20))
    if args.check and not report.identical:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
