---
name: toon-django
description: Official toon-django usage guidance. Use when integrating or troubleshooting toon-django in a Django project, including ToonResponse for plain Django views, the text/toon parsers and renderers for Django REST Framework, Django Ninja and Django Modern REST, the dmr, drf and ninja extras, and toon-format version compatibility.
---

# toon-django

Official toon-django skill for using the library's current APIs and conventions in
Django projects.

Use this skill when changing a Django application where `toon-django` is already
installed. It describes consumer-side integration and usage; do not modify the
toon-django library itself unless the user asks to change the library.

## Quick Reference

- Return TOON from a plain Django view with `toon_django.http.ToonResponse`, used like
  `JsonResponse`; see [Plain Django views](#plain-django-views).
- Accept and emit `text/toon` with the `ToonParser` and `ToonRenderer` of
  `toon_django.contrib.rest_framework` (extra `drf`), `toon_django.contrib.ninja`
  (extra `ninja`) or `toon_django.contrib.dmr` (extra `dmr`); see
  [Framework integrations](#framework-integrations).
- The media type is always `text/toon`.
- There are no settings, models or migrations; nothing needs to be added to
  `INSTALLED_APPS` to use these classes.
- toon-django requires `toon-format>=1.0.0`; see
  [toon-format compatibility](#toon-format-compatibility).

## Install

```console
pip install toon-django            # ToonResponse only
pip install "toon-django[drf]"     # Django REST Framework
pip install "toon-django[ninja]"   # Django Ninja
pip install "toon-django[dmr]"     # Django Modern REST (Python 3.11+)
```

Do not import a `contrib` module unless its extra, or the framework itself, is
installed: each one imports its framework at module level. The `contrib` modules are
independent of each other and of `toon_django.http`.

## Plain Django views

`ToonResponse(data, *, safe=True, toon_dumps_params=None, **kwargs)` encodes `data`
with `toon_format.encode` and sets `Content-Type: text/toon`:

```python
from http import HTTPStatus

from toon_django.http import ToonResponse


def article(request):
    return ToonResponse({"id": 1, "title": "Hello"})


def tags(request):
    return ToonResponse(["django", "toon"], safe=False, status=HTTPStatus.OK)
```

- With `safe=True` (the default), non-`dict` data raises `TypeError`; pass
  `safe=False` for lists and other values, as with `JsonResponse`.
- `content_type`, `status`, `reason`, `charset` and `headers` are passed to
  `HttpResponse`. The default `content_type` is `text/toon`, without a charset.
- `toon_dumps_params` is a dictionary of keyword arguments for
  `toon_format.encode(data, **toon_dumps_params)`, like `json_dumps_params` of
  `JsonResponse`. It accepts the toon-format 1.x encoding options, typed by
  `toon_django.http.ToonDumpsParams`: `indent_size` (default `2`), `delimiter`
  (`","`, `"\t"` or `"|"`, or a `toon_format.Delimiter`), `default` (called with values
  TOON cannot represent, like `default` of `json.dumps`) and `sort_keys`:

  ```python
  ToonResponse(data, toon_dumps_params={"delimiter": "|", "indent_size": 4, "default": str})
  ```

- toon-format encodes dicts and other mappings, lists, tuples, sets, primitives,
  `Decimal`, `datetime`, `date` and `time` (as ISO 8601 strings), UUIDs, paths, enums,
  dataclasses, attrs classes and Pydantic models; anything else raises `TypeError`
  unless `default` converts it. Pass plain Python data, not model instances or
  querysets.

## Framework integrations

Every integration provides a `ToonParser` for `text/toon` request bodies and a
`ToonRenderer` for `text/toon` responses. Keep JSON next to them unless the API must
speak only TOON.

### Django REST Framework

```python
from rest_framework.viewsets import ModelViewSet

from toon_django.contrib.rest_framework import ToonParser, ToonRenderer


class ArticleViewSet(ModelViewSet):
    parser_classes = [ToonParser]
    renderer_classes = [ToonRenderer]
```

Or globally, keeping JSON:

```python
REST_FRAMEWORK = {
    "DEFAULT_PARSER_CLASSES": [
        "toon_django.contrib.rest_framework.ToonParser",
        "rest_framework.parsers.JSONParser",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "toon_django.contrib.rest_framework.ToonRenderer",
        "rest_framework.renderers.JSONRenderer",
    ],
}
```

- Clients send `Content-Type: text/toon` to use the parser and `Accept: text/toon` to
  get the renderer.
- The parser reads the body with the request encoding (default `utf-8`) and turns a
  `ValueError` from decoding, including `toon_format.ToonDecodeError`, into
  `ParseError` (`400 Bad Request`).
- The renderer returns an empty body for `None` data.

### Django Ninja

```python
from ninja import NinjaAPI

from toon_django.contrib.ninja import ToonParser, ToonRenderer

api = NinjaAPI(parser=ToonParser(), renderer=ToonRenderer())
```

Ninja uses one parser and one renderer per API, so this `NinjaAPI` reads every request
body as TOON and answers every request in TOON. Use a separate `NinjaAPI` instance to
offer TOON next to a JSON API. Decoding errors are not converted; they propagate from
`toon_format.decode`.

### Django Modern REST

```python
from dmr.controller import Controller

from toon_django.contrib.dmr import ToonParser, ToonRenderer


class ArticleController(Controller):
    parsers = [ToonParser()]
    renderers = [ToonRenderer()]
```

- `toon_django.contrib.dmr` defines its classes only on Python 3.11 and newer; on 3.10
  the import fails.
- The parser ignores `deserializer_hook`, does not convert decoding errors, and adds no
  response specs.
- The renderer encodes the value it receives with `toon_format.encode` and does not call
  `serializer_hook`, so it needs data `toon_format` can already encode.

## toon-format compatibility

toon-django requires `toon-format>=1.0.0` and uses only its public API: `encode` with
keyword-only options, `decode`, and `ToonDecodeError` (a `ValueError`). toon-format
0.9 is not supported. Projects that pinned `toon-format==0.9.0b1` or pass `options`
to `ToonResponse` must follow the `toon-django-upgrade` skill.

## Troubleshooting

An `ImportError` from `toon_django.contrib` means the matching extra is not installed,
or, for `dmr`, that Python is older than 3.11. If TOON bodies are rejected or responses
come back in another format, check that the client sends `Content-Type: text/toon` and
`Accept: text/toon`, and that the parser and renderer are configured on that view, API
or controller. For the complete reference, consult the installed package's README and
source.
