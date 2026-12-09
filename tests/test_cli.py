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
