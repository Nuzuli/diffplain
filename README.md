# diffplain

Explain the difference between two text files in **plain language** — not a
cryptic unified diff, just: what was added, removed, or changed, where, and how
similar the two texts still are.

Zero dependencies (Python standard library only). Reports in English or
Bahasa Indonesia.

## Install

```bash
pip install diffplain
```

## Usage

```bash
diffplain old.txt new.txt
diffplain old.txt new.txt --lang id   # laporan Bahasa Indonesia
diffplain old.txt new.txt --json      # machine-readable output
diffplain old.txt new.txt --check     # exit 1 if different (CI-friendly)
cat new.txt | diffplain old.txt -     # one side from stdin
```

Example output:

```text
A moderate change.
3 lines -> 4 lines | +1 added, -0 removed, 1 changed, 2 unchanged | 57.1% similar

Changed at old line 2 -> new line 2:
  - harga: Rp100.000
  + harga: Rp150.000

Added at new line 4:
  + stok: tersedia
```

## What it tells you

- **Verdict first**: identical / whitespace-only / small / moderate / large change
- Line counts, added/removed/changed/unchanged totals, similarity percentage
- Every change block with its line numbers, old lines marked `-`, new lines `+`
- **Whitespace-only changes are called out** — when only spaces, tabs, or
  indentation moved, diffplain says so instead of making you hunt for a
  content change that is not there
- Long diffs are trimmed to the first 20 blocks; `--full` shows everything

## Exit codes

- `0` — ran fine (and with `--check`: texts are identical)
- `1` — with `--check`: texts differ
- `2` — could not read a file, or both sides were stdin

## License

MIT
