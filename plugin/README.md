# pytest-bluemage

A pytest plugin that reports results to [Blue Mage](https://github.com/alvis051/bluemage),
linking each test to the test case it covers.

```bash
pip install pytest-bluemage
```

Mark a test with the case it covers:

```python
import pytest


@pytest.mark.case("CHK-1")
def test_coupon_applies(): ...
```

Report to a running Blue Mage server:

```bash
pytest --bluemage-url http://localhost:8000 --bluemage-project CHK
```

Or write the results to a file and upload them later, for CI with no network path to the
server:

```bash
pytest --bluemage-offline results.json --bluemage-project CHK
bluemage run upload results.json    # from the bluemage package
```

Unmarked tests are reported too, as *unresolved*, so the server lists the tests still
waiting for a case link.

## Options

| Option | Environment variable | Meaning |
|---|---|---|
| `--bluemage-url` | `BLUEMAGE_URL` | Server to report to |
| `--bluemage-project` | `BLUEMAGE_PROJECT` | Project key, e.g. `CHK` |
| `--bluemage-offline PATH` | | Write the payload to `PATH` instead of posting it |
| `--bluemage-cases KEYS` | | Run only tests marked with one of these comma-separated case keys |
| `--bluemage-external-id` | | Stable id for this run; uploads with the same id add to the same run |
| `--bluemage-run-name` | | Human-readable run name |
| `--bluemage-actor` | `BLUEMAGE_ACTOR` | Who ran it (default `local`) |

Without `--bluemage-url` or `--bluemage-offline`, nothing is reported.
