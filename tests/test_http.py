from http import HTTPStatus

import pytest
import toon_format as toon

from toon_django.http import ToonResponse


class TestToonResponse:
    def test_default_args(self) -> None:
        response = ToonResponse({"key": "value"})

        assert response.status_code == HTTPStatus.OK
        assert response["Content-Type"] == "text/toon"
        assert toon.decode(response.content.decode()) == {"key": "value"}

    def test_custom_content_type(self) -> None:
        response = ToonResponse({}, content_type="text/toon; charset=utf-8")

        assert response["Content-Type"] == "text/toon; charset=utf-8"

    def test_custom_status_code(self) -> None:
        response = ToonResponse({}, status=HTTPStatus.CREATED)

        assert response.status_code == HTTPStatus.CREATED

    def test_non_dict_not_safe(self) -> None:
        with pytest.raises(TypeError):
            ToonResponse([1, 2, 3])

    def test_list(self) -> None:
        response = ToonResponse([1, 2, 3], safe=False)

        assert toon.decode(response.content.decode()) == [1, 2, 3]

    def test_toon_dumps_params(self) -> None:
        response = ToonResponse(
            {"b": [{"x": 1, "y": 2}], "a": 1},
            toon_dumps_params={"delimiter": "|", "indent_size": 4, "sort_keys": True},
        )

        assert response.content == b"a: 1\nb[1|]{x|y}:\n    1|2"

    def test_toon_dumps_params_default(self) -> None:
        response = ToonResponse({"value": object()}, toon_dumps_params={"default": lambda _: "fallback"})

        assert toon.decode(response.content.decode()) == {"value": "fallback"}
