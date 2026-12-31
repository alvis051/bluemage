# Releasing

`bluemage`, `pytest-bluemage` and `bluemage-worker` are released together: one version,
one `vX.Y.Z` tag, one changelog. The plugin and the worker speak the server's API, so equal
versions mean "tested together", and nobody has to keep a compatibility table. The cost is
that a package sometimes gets a new version with no changes of its own.

## Cutting a release

1. Merge PRs to `main` with [conventional commits](https://www.conventionalcommits.org/).
   While the version is 0.x, `fix:` bumps the patch, and `feat:` or a breaking change
   (`feat!:`) bumps the minor. `docs:`, `ci:`, `build:`, `test:` and `chore:` don't cause a
   release.
2. [release-please](https://github.com/googleapis/release-please) keeps a release PR open
   with the next version and changelog. Merge it when you want to release.
3. `.github/workflows/release.yml` then tags the release and creates the GitHub Release,
   runs all of CI, publishes to TestPyPI, publishes to PyPI, and attaches the files to the
   GitHub Release.

The files published are the ones CI's `package` job built and smoke-tested in that same
run; nothing is rebuilt. Publishing uses OIDC trusted publishing, so there are no API
tokens, and each file gets a provenance attestation.

If a publish job fails, fix the cause and use "Re-run failed jobs": files already uploaded
are skipped. PyPI never lets a version's files be replaced, so a bad release is fixed by
yanking it on PyPI and releasing the next patch version.

## One-time setup

**GitHub**, in the repository settings:

- Actions → General → Workflow permissions: tick "Allow GitHub Actions to create and approve
  pull requests". release-please can't open its PR without it.
- Environments: create the six below. Restrict each to the `main` branch, and add yourself as
  a required reviewer on the three `pypi-*` ones, so nothing reaches PyPI without approval.

**PyPI and TestPyPI**: add a pending publisher per package on each site, under Account →
Publishing. Owner `alvis051`, repository `bluemage`, workflow `release.yml`, and:

| Project name | Environment on pypi.org | Environment on test.pypi.org |
|---|---|---|
| `bluemage` | `pypi-bluemage` | `testpypi-bluemage` |
| `pytest-bluemage` | `pypi-pytest-bluemage` | `testpypi-pytest-bluemage` |
| `bluemage-worker` | `pypi-bluemage-worker` | `testpypi-bluemage-worker` |

The environments differ per package because PyPI accepts only one pending publisher for
each combination of repository, workflow and environment. A pending publisher doesn't
reserve the name; the first upload does.
