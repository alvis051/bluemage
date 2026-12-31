# bluemage-worker

The runner for [Blue Mage](https://github.com/alvis051/bluemage). It claims a queued job
from a Blue Mage server, clones the project's repository, runs its test command for the
plan's cases, and reports the results back.

```bash
pip install bluemage-worker
export BLUEMAGE_RUNNER_TOKEN=...     # the same token the server has
bluemage-worker --url http://localhost:8000
```

The worker appends `--bluemage-cases=KEY,...` to the project's test command, and
[`pytest-bluemage`](https://pypi.org/project/pytest-bluemage/) deselects every test not
marked with one of those keys, so the repository under test needs `pytest-bluemage`
installed.

> **No isolation yet.** The worker runs the test command directly on its host. Only point it
> at repositories you trust.

A suite that runs and reports failures is a succeeded job with a completed run. Only an
infrastructure failure (a failed checkout, a missing command, a timeout) fails the job.
