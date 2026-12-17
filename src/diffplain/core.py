"""Core logic for diffplain: explain the difference between two texts plainly."""

from __future__ import annotations

import difflib
from dataclasses import dataclass, field


@dataclass
class Change:
    """One changed block between the old and new text."""

    kind: str  # "added" | "removed" | "changed"
    old_start: int  # 1-based line number in old text (0 when pure addition at start)
    new_start: int  # 1-based line number in new text
    old_lines: list[str] = field(default_factory=list)
    new_lines: list[str] = field(default_factory=list)
    whitespace_only: bool = False


@dataclass
class DiffReport:
    old_line_count: int
    new_line_count: int
    added: int
    removed: int
    changed_old: int
    changed_new: int
    unchanged: int
    similarity: float  # 0.0 - 1.0
    changes: list[Change] = field(default_factory=list)

    @property
    def identical(self) -> bool:
        return not self.changes

    @property
    def whitespace_only(self) -> bool:
        return bool(self.changes) and all(c.whitespace_only for c in self.changes)

    @property
    def verdict(self) -> str:
        if self.identical:
            return "identical"
        if self.whitespace_only:
            return "whitespace-only"
        if self.similarity >= 0.9:
            return "small"
        if self.similarity >= 0.5:
            return "moderate"
        return "large"

    def to_dict(self) -> dict:
        return {
            "old_lines": self.old_line_count,
            "new_lines": self.new_line_count,
            "added": self.added,
            "removed": self.removed,
            "changed_old": self.changed_old,
            "changed_new": self.changed_new,
            "unchanged": self.unchanged,
            "similarity_percent": round(self.similarity * 100, 1),
            "verdict": self.verdict,
            "changes": [
                {
                    "kind": c.kind,
                    "old_start": c.old_start,
                    "new_start": c.new_start,
                    "old_lines": c.old_lines,
                    "new_lines": c.new_lines,
                    "whitespace_only": c.whitespace_only,
                }
                for c in self.changes
            ],
        }


def _is_whitespace_only(old: list[str], new: list[str]) -> bool:
    return [line.strip() for line in old] == [line.strip() for line in new]


def analyze(old_text: str, new_text: str) -> DiffReport:
    old_lines = old_text.splitlines()
    new_lines = new_text.splitlines()
    matcher = difflib.SequenceMatcher(a=old_lines, b=new_lines, autojunk=False)

    added = removed = changed_old = changed_new = unchanged = 0
    changes: list[Change] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            unchanged += i2 - i1
            continue
        old_block = old_lines[i1:i2]
        new_block = new_lines[j1:j2]
        if tag == "insert":
            kind = "added"
            added += len(new_block)
        elif tag == "delete":
            kind = "removed"
            removed += len(old_block)
        else:  # replace
            kind = "changed"
            changed_old += len(old_block)
            changed_new += len(new_block)
        changes.append(
            Change(
                kind=kind,
                old_start=i1 + 1 if old_block else i1,
                new_start=j1 + 1 if new_block else j1,
                old_lines=old_block,
                new_lines=new_block,
                whitespace_only=bool(old_block)
                and bool(new_block)
                and _is_whitespace_only(old_block, new_block),
            )
        )

    return DiffReport(
        old_line_count=len(old_lines),
        new_line_count=len(new_lines),
        added=added,
        removed=removed,
        changed_old=changed_old,
        changed_new=changed_new,
        unchanged=unchanged,
        similarity=matcher.ratio(),
        changes=changes,
    )


_STRINGS = {
    "en": {
        "identical": "The two texts are identical. Nothing changed.",
        "whitespace-only": "Only whitespace changed (spaces/tabs/indentation). "
        "The visible content is the same.",
        "small": "A small change.",
        "moderate": "A moderate change.",
        "large": "A large change - most of the text is different.",
        "summary": "{old} lines -> {new} lines | +{added} added, -{removed} removed, "
        "{changed} changed, {unchanged} unchanged | {sim:.1f}% similar",
        "added_at": "Added at new line {line}:",
        "removed_at": "Removed from old line {line}:",
        "changed_at": "Changed at old line {old} -> new line {new}:",
        "ws_note": " (whitespace only)",
        "more": "... and {n} more change block(s) not shown (use --full)",
    },
    "id": {
        "identical": "Kedua teks identik. Tidak ada yang berubah.",
        "whitespace-only": "Hanya spasi/tab/indentasi yang berubah. "
        "Isi yang terlihat sama persis.",
        "small": "Perubahan kecil.",
        "moderate": "Perubahan sedang.",
        "large": "Perubahan besar - sebagian besar teks berbeda.",
        "summary": "{old} baris -> {new} baris | +{added} ditambah, -{removed} dihapus, "
        "{changed} diubah, {unchanged} tetap | {sim:.1f}% mirip",
        "added_at": "Ditambah di baris baru {line}:",
        "removed_at": "Dihapus dari baris lama {line}:",
        "changed_at": "Diubah di baris lama {old} -> baris baru {new}:",
        "ws_note": " (hanya spasi)",
        "more": "... dan {n} blok perubahan lagi tidak ditampilkan (pakai --full)",
    },
}


def render(report: DiffReport, lang: str = "en", max_blocks: int = 20) -> str:
    s = _STRINGS.get(lang, _STRINGS["en"])
    lines = [s[report.verdict]]
    lines.append(
        s["summary"].format(
            old=report.old_line_count,
            new=report.new_line_count,
            added=report.added,
            removed=report.removed,
            changed=max(report.changed_old, report.changed_new),
            unchanged=report.unchanged,
            sim=report.similarity * 100,
        )
    )
    shown = report.changes if max_blocks <= 0 else report.changes[:max_blocks]
    for change in shown:
        note = s["ws_note"] if change.whitespace_only else ""
        lines.append("")
        if change.kind == "added":
            lines.append(s["added_at"].format(line=change.new_start) + note)
        elif change.kind == "removed":
            lines.append(s["removed_at"].format(line=change.old_start) + note)
        else:
            lines.append(
                s["changed_at"].format(old=change.old_start, new=change.new_start) + note
            )
        lines.extend(f"  - {line}" for line in change.old_lines)
        lines.extend(f"  + {line}" for line in change.new_lines)
    hidden = len(report.changes) - len(shown)
    if hidden > 0:
        lines.append("")
        lines.append(s["more"].format(n=hidden))
    return "\n".join(lines)
