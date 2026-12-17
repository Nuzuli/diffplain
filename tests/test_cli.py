import json

from diffplain.cli import main


def _write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_cli_identical(tmp_path, capsys):
    old = _write(tmp_path, "old.txt", "a\nb\n")
    new = _write(tmp_path, "new.txt", "a\nb\n")
    assert main([old, new]) == 0
    assert "identical" in capsys.readouterr().out


def test_cli_check_exit_codes(tmp_path):
    old = _write(tmp_path, "old.txt", "a\n")
    new = _write(tmp_path, "new.txt", "a\nb\n")
    assert main([old, new, "--check"]) == 1
    assert main([old, old, "--check"]) == 0


def test_cli_json(tmp_path, capsys):
    old = _write(tmp_path, "old.txt", "a\n")
    new = _write(tmp_path, "new.txt", "a\nb\n")
    assert main([old, new, "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["added"] == 1


def test_cli_lang_id(tmp_path, capsys):
    old = _write(tmp_path, "old.txt", "a\n")
    new = _write(tmp_path, "new.txt", "a\nb\n")
    assert main([old, new, "--lang", "id"]) == 0
    assert "ditambah" in capsys.readouterr().out


def test_cli_missing_file(tmp_path):
    assert main([str(tmp_path / "nope.txt"), str(tmp_path / "nope2.txt")]) == 2


def test_cli_both_stdin_rejected():
    assert main(["-", "-"]) == 2
