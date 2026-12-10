from datetime import date

import pytest

from taskdesk import store


def sample():
    tasks = []
    store.add_task(tasks, "write report", date(2026, 12, 20))
    store.add_task(tasks, "buy milk", date(2026, 12, 10))
    store.add_task(tasks, "learn pytest")
    store.set_status(tasks, 2, "done")
    return tasks


def test_add_assigns_incrementing_ids():
    tasks = sample()
    assert [t["id"] for t in tasks] == [1, 2, 3]


def test_filter_by_status():
    done = store.filter_tasks(sample(), status="done")
    assert [t["title"] for t in done] == ["buy milk"]


def test_filter_due_before_ignores_tasks_without_date():
    found = store.filter_tasks(sample(), due_before=date(2026, 12, 15))
    assert [t["id"] for t in found] == [2]


def test_filter_due_on():
    found = store.filter_tasks(sample(), due_on=date(2026, 12, 20))
    assert [t["id"] for t in found] == [1]


def test_overdue_skips_finished_tasks():
    found = store.filter_tasks(sample(), overdue=True, today=date(2026, 12, 25))
    assert [t["id"] for t in found] == [1]


def test_bad_status_rejected():
    with pytest.raises(ValueError):
        store.set_status(sample(), 1, "finished")


def test_missing_id_raises():
    with pytest.raises(KeyError):
        store.remove_task(sample(), 99)


def test_save_and_load_round_trip(tmp_path):
    f = tmp_path / "t.json"
    tasks = sample()
    store.save(f, tasks)
    assert store.load(f) == tasks
