import json

from dirstat.cli import main


def test_cli_text_output(tmp_path, capsys):
    (tmp_path / "a.py").write_text("x = 1\n")
    rc = main([str(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 0
    assert ".py" in out
    assert "largest files" in out


def test_cli_json_output(tmp_path, capsys):
    (tmp_path / "a.py").write_text("x = 1\n")
    (tmp_path / "b.md").write_text("# hi\n")
    main([str(tmp_path), "--json"])
    data = json.loads(capsys.readouterr().out)
    assert data["total_files"] == 2
    assert data["by_ext"][".py"]["files"] == 1


def test_cli_ignore_option(tmp_path, capsys):
    (tmp_path / "keep.py").write_text("x = 1\n")
    skip = tmp_path / "skipme"
    skip.mkdir()
    (skip / "x.py").write_text("y = 2\n")
    main([str(tmp_path), "--json", "--ignore", "skipme"])
    data = json.loads(capsys.readouterr().out)
    assert data["total_files"] == 1
