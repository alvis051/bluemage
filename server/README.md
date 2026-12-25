# bluemage

The Blue Mage server, CLI and dashboard: a system of record for tests. It links the test
cases you write to the automated tests that actually run, and records every run.

- Projects, a suite tree, and versioned test cases (manual and automated). Case keys such
  as `CHK-42` never change, and results pin the case version they ran against.
- Results ingested from pytest (via [`pytest-bluemage`](https://pypi.org/project/pytest-bluemage/))
  and from JUnit XML. Results whose case key matches nothing are stored as *unresolved*,
  never dropped.
- Test plans that freeze their case list, manual execution, and plan coverage.
- A dashboard for runs, plans, flaky tests, pass-rate trends and failure categories.
- A runner protocol that [`bluemage-worker`](https://pypi.org/project/bluemage-worker/)
  uses to execute a plan and report back.

> **Status: early (0.x).** The write API has no authentication yet. Run it on localhost or
> a private network, not on the public internet.

## Quickstart

```bash
pip install bluemage
bluemage db upgrade        # creates ./bluemage.db (SQLite)
bluemage seed              # optional: a demo project
bluemage serve             # API and dashboard on http://127.0.0.1:8000
```

## Configuration

Environment variables, also read from `.env`:

| Variable | Default | Meaning |
|---|---|---|
| `BLUEMAGE_DATABASE_URL` | `sqlite:///./bluemage.db` | SQLAlchemy database URL |
| `BLUEMAGE_RUNNER_TOKEN` | unset | Enables the runner endpoints; workers send it as a bearer token |
| `BLUEMAGE_FRONTEND_DIST` | unset | Serve a dashboard build from this directory instead of the bundled one |

The CLI's other commands (`bluemage project`, `case`, `run`, `plan`) talk to a running
server over HTTP. See `bluemage --help`.

Source, docs and issues: <https://github.com/alvis051/bluemage>
