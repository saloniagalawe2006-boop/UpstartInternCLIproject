"""Loading, saving and filtering tasks. Tasks are kept in a JSON file."""
import json
import os
from datetime import date
from pathlib import Path

STATUSES = ("todo", "doing", "done")
DEFAULT_FILE = Path.home() / ".taskdesk.json"


def data_path(override=None):
    """Pick the storage file: --file flag, then TASKDESK_FILE, then home dir."""
    if override:
        return Path(override)
    env = os.environ.get("TASKDESK_FILE")
    return Path(env) if env else DEFAULT_FILE


def load(path):
    path = Path(path)
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise ValueError(f"{path} is not valid JSON, fix or delete it")


def save(path, tasks):
    path = Path(path)
    path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def add_task(tasks, title, due=None):
    new_id = max((t["id"] for t in tasks), default=0) + 1
    task = {
        "id": new_id,
        "title": title,
        "status": "todo",
        "due": due.isoformat() if due else None,
        "created": date.today().isoformat(),
    }
    tasks.append(task)
    return task


def get_task(tasks, task_id):
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise KeyError(f"no task with id {task_id}")


def set_status(tasks, task_id, status):
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}")
    task = get_task(tasks, task_id)
    task["status"] = status
    return task


def remove_task(tasks, task_id):
    task = get_task(tasks, task_id)
    tasks.remove(task)
    return task


def filter_tasks(tasks, status=None, due_on=None, due_before=None,
                 overdue=False, today=None):
    """Return tasks matching every filter that was given."""
    today = today or date.today()
    result = []
    for t in tasks:
        due = date.fromisoformat(t["due"]) if t["due"] else None
        if status and t["status"] != status:
            continue
        if due_on and due != due_on:
            continue
        if due_before and (due is None or due >= due_before):
            continue
        if overdue and (due is None or due >= today or t["status"] == "done"):
            continue
        result.append(t)
    return sorted(result, key=lambda t: (t["due"] is None, t["due"] or "", t["id"]))
