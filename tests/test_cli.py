import json

from specfirst_qa.cli import main


def test_cli_json(capsys):
    assert main(["Build a dashboard for analysts from a CSV file.", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert "score" in data
    assert "clarifications" in data


def test_cli_min_score_gate(capsys):
    assert main(["Build something simple and fast.", "--min-score", "70"]) == 2
    capsys.readouterr()


def test_cli_brief(capsys):
    assert main(["Build a dashboard.", "--brief"]) == 0
    assert "Agent Task Brief" in capsys.readouterr().out


def test_cli_multiple_files(tmp_path, capsys):
    first = tmp_path / "first.md"
    second = tmp_path / "second.md"
    first.write_text("Build a dashboard.", encoding="utf-8")
    second.write_text("Build a report.", encoding="utf-8")
    assert main(["--file", str(first), "--file", str(second), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 2
    assert data[0]["file"] == str(first)


def test_cli_missing_file_is_a_clean_error(capsys):
    assert main(["--file", "does-not-exist.md"]) == 2
    assert "cannot read" in capsys.readouterr().err
