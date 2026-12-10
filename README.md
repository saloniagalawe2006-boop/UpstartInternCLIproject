# taskdesk

A small command-line task manager written in Python. Built as the capstone for
my Python Programming course.

Tasks are stored in a JSON file, so there is no database and no third-party
dependency. The CLI uses `argparse` subcommands (`taskdesk add`, `taskdesk list`,
and so on), the same style as `git` or `pip`.

## Install

Needs Python 3.9 or newer.

```bash
git clone https://github.com/saloniagalawe2006-boop/UpstartInternCLIproject.git
cd UpstartInternCLIproject
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

After this the `taskdesk` command is available. `python -m taskdesk` works too.

## Usage

```bash
taskdesk add "Finish capstone" --due 2026-12-30
taskdesk add "Record demo video"
taskdesk start 1          # status -> doing
taskdesk done 1           # status -> done
taskdesk reopen 1         # back to todo
taskdesk remove 2
```

### Listing and filtering

```bash
taskdesk list                          # everything, soonest due date first
taskdesk list --status todo            # todo | doing | done
taskdesk list --due-on 2026-12-30      # due on exactly this day
taskdesk list --due-before 2027-01-01  # due before this day
taskdesk list --overdue                # past due and not done
taskdesk list --status todo --due-before 2027-01-01   # filters combine
```

Example output:

```
ID   STATUS  DUE         TITLE
1    doing   2026-12-30  Finish capstone
```

### Where the data lives

By default tasks go in `~/.taskdesk.json`. To use another file, pass
`--file path.json` or set the `TASKDESK_FILE` environment variable.

## Tests

```bash
pytest
```

11 tests cover the storage and filter logic (`tests/test_store.py`) and the
CLI end to end (`tests/test_cli.py`). Tests use temporary files, so they never
touch your real task list.

## Project layout

```
src/taskdesk/
    cli.py      argparse setup and command handling
    store.py    load/save/filter logic, no printing
tests/
pyproject.toml
```

## Design decisions

- **JSON file over SQLite.** A task list is small, and a JSON file is easy to
  inspect and fix by hand.
- **Logic separated from the CLI.** `store.py` never prints or reads arguments,
  which made it easy to test the filters directly.
- **`main()` returns an exit code** instead of calling `sys.exit` itself, so
  tests can call it and check the result. Errors go to stderr with exit code 1.
- **Tasks without a due date** are left out of `--due-before` and `--overdue`,
  since there is nothing to compare.
- **Dates must be `YYYY-MM-DD`**, to avoid day/month confusion.

## Possible next steps

Editing a task's title, priorities, and a `--sort` option.