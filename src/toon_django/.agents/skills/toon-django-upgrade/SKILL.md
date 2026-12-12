---
name: toon-django-upgrade
description: Official toon-django upgrade guidance. Use when upgrading toon-django or toon-format in a Django project, or when fixing errors from APIs it no longer supports, such as the options argument of ToonResponse, toon_format.EncodeOptions, or a toon-format==0.9.0b1 pin.
---

# Upgrade toon-django

Use this skill when upgrading `toon-django` in a Django project. It changes the
project's code, never the toon-django library itself.

1. Find the installed version (`pip show toon-django`, or the lock file) and the
   target version.
2. Apply, in order, every section below whose version is newer than the installed
   one and not newer than the target. `Unreleased` describes changes not yet
   published.
3. Run the project's tests and fix what remains.

For how to use the current APIs, follow the `toon-django` skill.

## Unreleased

### toon-format 1.x is required

toon-django now requires `toon-format>=1.0.0`. Remove any pin to toon-format 0.9,
such as `toon-format==0.9.0b1`, from the project's dependencies, then refresh the lock
file with the package manager instead of editing it (for example
`uv lock --upgrade-package toon-format`).

Find the affected code:

```console
grep -rnE "toon[-_]format" --include=*.txt --include=*.toml --include=*.cfg --include=*.in --include=Pipfile .
grep -rnE "EncodeOptions|DecodeOptions|DelimiterKey|count_tokens|estimate_savings|compare_formats" --include=*.py .
```

Code that calls `toon_format` directly must follow the toon-format 1.0 migration
guide (https://github.com/toon-format/toon-python/blob/main/docs/migration.md): the
options types are gone, `encode` and `decode` take options as keyword arguments, and
values TOON cannot represent raise `TypeError` instead of becoming `null`.

### `ToonResponse(options=...)` became `ToonResponse(toon_dumps_params=...)`

`ToonResponse` no longer accepts `options`; passing it raises `TypeError`. Encoding
options go in `toon_dumps_params`, a dictionary of keyword arguments for
`toon_format.encode`, typed by `toon_django.http.ToonDumpsParams`.

Find the affected code:

```console
grep -rnE "ToonResponse\(|options\s*=" --include=*.py .
```

The pattern also matches unrelated `options=` arguments and every `ToonResponse`
call; keep only the `ToonResponse` calls that pass `options`, including through
`**kwargs`. Step 3 catches the ones it misses.

Rename the argument and its keys: `indent` becomes `indent_size`, and `delimiter`
keeps its name but takes only the character (`","`, `"\t"` or `"|"`, or a
`toon_format.Delimiter`), so `"comma"`, `"tab"` and `"pipe"` become `","`, `"\t"` and
`"|"`. `lengthMarker` has no replacement, as TOON no longer has length markers: drop
it.

```python
# Before
from toon_format import EncodeOptions

options: EncodeOptions = {"delimiter": "|", "indent": 4, "lengthMarker": "#"}
return ToonResponse(data, options=options)

# After
from toon_django.http import ToonDumpsParams

params: ToonDumpsParams = {"delimiter": "|", "indent_size": 4}
return ToonResponse(data, toon_dumps_params=params)
```

`toon_dumps_params` also accepts `default`, called with values TOON cannot represent
(for example `{"default": str}`), and `sort_keys`. If a view relied on toon-format 0.9
turning unsupported values into `null`, pass a `default` or convert the data before
building the response.
