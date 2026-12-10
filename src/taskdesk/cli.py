import argparse
import sys
from datetime import date

from . import __version__, store


def parse_date(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a date, use YYYY-MM-DD")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="taskdesk", description="A small command-line task manager."
    )
    parser.add_argument("--version", action="version", version=f"taskdesk {__version__}")
    parser.add_argument("--file", help="path to the tasks file (default: ~/.taskdesk.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a new task")
    p_add.add_argument("title")
    p_add.add_argument("--due", type=parse_date, metavar="YYYY-MM-DD")

    p_list = sub.add_parser("list", help="show tasks, optionally filtered")
    p_list.add_argument("--status", choices=store.STATUSES)
    p_list.add_argument("--due-on", type=parse_date, metavar="YYYY-MM-DD")
    p_list.add_argument("--due-before", type=parse_date, metavar="YYYY-MM-DD")
    p_list.add_argument("--overdue", action="store_true", help="only unfinished tasks past their due date")

    for name, text in (("start", "mark a task as doing"),
                       ("done", "mark a task as done"),
                       ("reopen", "put a task back to todo")):
        p = sub.add_parser(name, help=text)
        p.add_argument("id", type=int)

    p_rm = sub.add_parser("remove", help="delete a task")
    p_rm.add_argument("id", type=int)

    return parser


def print_table(tasks):
    if not tasks:
        print("No tasks found.")
        return
    print(f"{'ID':<4} {'STATUS':<7} {'DUE':<10}  TITLE")
    for t in tasks:
        print(f"{t['id']:<4} {t['status']:<7} {t['due'] or '-':<10}  {t['title']}")


STATUS_FOR = {"start": "doing", "done": "done", "reopen": "todo"}


def main(argv=None):
    args = build_parser().parse_args(argv)
    path = store.data_path(args.file)

    try:
        tasks = store.load(path)

        if args.command == "add":
            task = store.add_task(tasks, args.title, args.due)
            store.save(path, tasks)
            print(f"Added task {task['id']}: {task['title']}")

        elif args.command == "list":
            shown = store.filter_tasks(
                tasks,
                status=args.status,
                due_on=args.due_on,
                due_before=args.due_before,
                overdue=args.overdue,
            )
            print_table(shown)

        elif args.command in STATUS_FOR:
            task = store.set_status(tasks, args.id, STATUS_FOR[args.command])
            store.save(path, tasks)
            print(f"Task {task['id']} is now {task['status']}")

        elif args.command == "remove":
            task = store.remove_task(tasks, args.id)
            store.save(path, tasks)
            print(f"Removed task {task['id']}: {task['title']}")

    except (KeyError, ValueError) as err:
        print(f"error: {err.args[0]}", file=sys.stderr)
        return 1
    return 0


def run():
    sys.exit(main())
