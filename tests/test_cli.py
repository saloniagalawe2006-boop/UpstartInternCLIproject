from taskdesk.cli import main


def run(tmp_path, *args):
    return main(["--file", str(tmp_path / "tasks.json"), *args])


def test_add_then_list(tmp_path, capsys):
    assert run(tmp_path, "add", "ship capstone", "--due", "2026-12-30") == 0
    assert run(tmp_path, "list") == 0
    out = capsys.readouterr().out
    assert "ship capstone" in out
    assert "2026-12-30" in out


def test_done_and_status_filter(tmp_path, capsys):
    run(tmp_path, "add", "one")
    run(tmp_path, "add", "two")
    run(tmp_path, "done", "1")
    capsys.readouterr()
    run(tmp_path, "list", "--status", "todo")
    out = capsys.readouterr().out
    assert "two" in out
    assert "one" not in out


def test_unknown_id_returns_error(tmp_path, capsys):
    assert run(tmp_path, "done", "42") == 1
    assert "no task with id 42" in capsys.readouterr().err
