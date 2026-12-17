# Changelog

## 0.1.0 — 2026-12-17

First release.

- Compare two text files (or stdin) and explain the difference in plain
  language: verdict, added/removed/changed/unchanged counts, similarity
  percentage, and every change block with line numbers.
- Whitespace-only changes detected and called out.
- English and Indonesian (`--lang id`) reports, `--json` output,
  `--full` for long diffs, `--check` CI-friendly exit codes.
- Zero dependencies.
