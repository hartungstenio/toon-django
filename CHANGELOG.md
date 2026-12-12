# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- A `toon-django` Agent Skill, following the [Library Skills](https://library-skills.io/) project, bundled with the package for integrating and using the library in Django projects.
- A `toon-django-upgrade` Agent Skill, bundled with the package, for upgrading projects across toon-django releases that require code changes.

### Changed

- **Breaking:** toon-django now requires `toon-format>=1.0.0`.
- **Breaking:** `ToonResponse` takes the encoding options of toon-format 1.x as keyword arguments in `toon_dumps_params` (`indent_size`, `delimiter`, `default`, `sort_keys`), typed by `toon_django.http.ToonDumpsParams`, instead of a toon-format 0.9 `EncodeOptions` dictionary in `options`.

### Fixed

- `ToonResponse` works with toon-format 1.x: importing `toon_django.http` no longer fails with `AttributeError` about `EncodeOptions`, and creating a response no longer fails with `TypeError` about the `options` keyword ([#16](https://github.com/hartungstenio/toon-django/issues/16)).
- The Django REST Framework parser returns `400 Bad Request` for malformed TOON bodies, now that `toon_format.ToonDecodeError` is a `ValueError`.

## [0.1.0] - 2026-10-01

### Added

- Django Ninja integration (`toon_django.contrib.ninja`).

### Changed

- The canonical media type is now `text/toon` across all integrations (was `application/x-toon`).

## [0.0.1] - 2026-08-13

### Added

- `ToonResponse`: a `JsonResponse`-style shortcut for returning TOON-encoded responses from plain Django views.
- Django Modern REST integration (`toon_django.contrib.dmr`).
- Django REST Framework integration (`toon_django.contrib.rest_framework`).

[Unreleased]: https://github.com/hartungstenio/toon-django/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/hartungstenio/toon-django/compare/0.0.1...v0.1.0
[0.0.1]: https://github.com/hartungstenio/toon-django/releases/tag/0.0.1
