from diffplain.core import analyze, render


def test_identical():
    r = analyze("a\nb\n", "a\nb\n")
    assert r.identical
    assert r.verdict == "identical"
    assert r.similarity == 1.0
    assert r.unchanged == 2


def test_empty_both():
    r = analyze("", "")
    assert r.identical
    assert r.old_line_count == 0


def test_added_lines():
    r = analyze("a\nb\n", "a\nb\nc\n")
    assert r.added == 1
    assert r.changes[0].kind == "added"
    assert r.changes[0].new_start == 3
    assert r.changes[0].new_lines == ["c"]


def test_removed_lines():
    r = analyze("a\nb\nc\n", "a\nc\n")
    assert r.removed == 1
    assert r.changes[0].kind == "removed"
    assert r.changes[0].old_lines == ["b"]


def test_changed_line():
    r = analyze("harga 100\n", "harga 150\n")
    assert r.changed_old == 1
    assert r.changed_new == 1
    assert r.changes[0].kind == "changed"


def test_whitespace_only():
    r = analyze("halo dunia\n", "  halo dunia\n")
    assert r.whitespace_only
    assert r.verdict == "whitespace-only"


def test_not_whitespace_only_when_content_changes():
    r = analyze("halo\n", "  halo!\n")
    assert not r.whitespace_only


def test_similarity_partial():
    old = "\n".join(f"line {i}" for i in range(10))
    new = "\n".join(f"line {i}" for i in range(9)) + "\nberbeda"
    r = analyze(old, new)
    assert 0.8 < r.similarity < 1.0
    assert r.verdict in {"small", "moderate"}


def test_large_change():
    r = analyze("a\nb\nc\n", "x\ny\nz\n")
    assert r.verdict == "large"
    assert r.similarity == 0.0


def test_to_dict_shape():
    d = analyze("a\n", "a\nb\n").to_dict()
    assert d["added"] == 1
    assert d["verdict"] == "small" or d["similarity_percent"] > 0
    assert d["changes"][0]["kind"] == "added"


def test_render_english():
    out = render(analyze("a\n", "a\nb\n"), lang="en")
    assert "added" in out
    assert "+ b" in out


def test_render_indonesian():
    out = render(analyze("a\n", "a\nb\n"), lang="id")
    assert "ditambah" in out
    assert "baris" in out


def test_render_identical_id():
    out = render(analyze("x\n", "x\n"), lang="id")
    assert "identik" in out


def test_render_truncates_blocks():
    old = "\n".join(f"keep {i}" for i in range(30))
    new_lines = []
    for i in range(30):
        new_lines.append(f"keep {i}")
        new_lines.append(f"extra {i}")
    out = render(analyze(old, "\n".join(new_lines)), max_blocks=5)
    assert "more change block" in out
    out_full = render(analyze(old, "\n".join(new_lines)), max_blocks=0)
    assert "more change block" not in out_full


def test_no_trailing_newline_difference_ignored():
    assert analyze("a\nb", "a\nb\n").identical
