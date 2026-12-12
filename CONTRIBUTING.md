# Contributing to toon-django

## Setup

Install [Hatch](https://hatch.pypa.io/) 1.18 or newer. It manages every environment,
so there is no virtual environment to create or activate. The default, test and type
check environments install every extra (`dmr`, `drf`, `ninja`).

Changes must work on every Python and Django version declared in `pyproject.toml`:
Python 3.10 to 3.14, Django 5.2 on all of them, and Django 6.0 and 6.1 on Python 3.12
and newer.

## Project structure

- Library code lives in `src/toon_django/`. It is a format integration: it encodes and
  decodes [TOON](https://pypi.org/project/toon-format) with `toon_format` and has no
  models, migrations or settings of its own; do not introduce any.
- `src/toon_django/http.py` holds `ToonResponse`, for plain Django views. It depends only
  on Django and `toon-format`.
- Integrations with optional frameworks live in `src/toon_django/contrib/<framework>/`, one
  self-contained `__init__.py` each, installed through an extra:

  | Module | Extra | Framework |
  |:--|:--|:--|
  | `contrib/dmr` | `dmr` | Django Modern REST (`dmr`, Python 3.11+) |
  | `contrib/rest_framework` | `drf` | Django REST Framework (`rest_framework`) |
  | `contrib/ninja` | `ninja` | Django Ninja (`ninja`) |

  Each exposes a `ToonParser` and a `ToonRenderer`. Never import a `contrib` module, or
  its framework, from the rest of the package, nor from another `contrib` module.
- Python version shims live in `src/toon_django/_compat.py`: import `override`,
  `NotRequired` and `Unpack` from there, never from `typing` or `typing_extensions`.
- Tests live in `tests/`, with the integration tests in `tests/contrib/`, and use the
  Django project in `tests/testapp/` (also the settings of `manage.py`).

## Checks

CI runs all of these:

```console
hatch test                            # current Python
hatch test tests/test_http.py         # a single file
hatch test --all                      # the full Python/Django matrix
hatch check code                      # Ruff lint
hatch check fmt                       # Ruff formatting
hatch check types                     # Pyrefly and mypy, strict mode
```

## Tests

Every behavior change needs tests:

- Group the tests for a class in one `Test<Name>` class, with methods named
  `test_<method>_<scenario>` (e.g. `test_parse_raises_parse_error_on_invalid_toon`), in
  the same order as the source file.
- Test modules of an integration start with `pytest.importorskip("<framework package>")`
  before importing it, so they are skipped when the extra is not installed.
- Check encoded output by decoding it with `toon_format.decode`, and build request
  bodies with `toon_format.encode`.

## Conventions

- Preserve strict typing and the existing type annotations; `src/` is checked by both
  mypy and Pyrefly in strict mode. Use `@override` on overridden methods.
- Follow the Ruff configuration, including the 120-character line limit and PEP 257
  docstrings.
- Use `text/toon` as the media type in every integration.
- Encode and decode only through `toon_format`; do not reimplement the format.
- A new integration gets its own `contrib/<framework>/` module, a matching extra in
  `[project.optional-dependencies]`, and that extra in the `features` of the `default`,
  `hatch-test` and `hatch-check-types` environments.

## GitHub Actions

- Every action used in `.github/workflows/` (and local `action.yml` files) is pinned by
  `.github/workflows/actions.lock`, managed by the `gh actions-lock` extension.
- After editing a workflow or `action.yml`, run `gh actions-lock` and commit the lockfile in
  the same change. Never edit `actions.lock` by hand.
- Check with `gh actions-lock --verify` (read-only). If a tag moved upstream, investigate
  before running `gh actions-lock --relock`; never use `--accept-moved` without confirming
  why the commit disappeared.
- New workflows must declare minimal `permissions` and use `persist-credentials: false` on
  `actions/checkout`.

## Documentation

- Update `README.md` when a change affects documented behavior, public APIs,
  installation, or usage examples.
- Add user-visible changes to the `[Unreleased]` section of `CHANGELOG.md`, under
  `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` or `Security`.

## Pull requests

Keep them small and focused. Describe what changed and why, how it was tested, and any
breaking changes or actions required from users.

## Issues

Include the toon-django, toon-format, Python and Django versions, and the version of the
framework involved (Django REST Framework, Django Ninja or Django Modern REST), steps to
reproduce, the expected and observed behavior, and any traceback. Leave out tokens,
credentials, and private data.
