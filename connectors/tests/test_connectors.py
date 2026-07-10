from app.connectors.mongo import _type_name
from app.connectors.sql import _normalize_url


def test_normalize_url_adds_psycopg_driver():
    assert (
        _normalize_url("postgresql://u:p@host:5432/db")
        == "postgresql+psycopg://u:p@host:5432/db"
    )


def test_normalize_url_handles_postgres_short_scheme():
    assert (
        _normalize_url("postgres://u:p@host:5432/db")
        == "postgresql+psycopg://u:p@host:5432/db"
    )


def test_normalize_url_leaves_explicit_driver_untouched():
    url = "postgresql+psycopg://u:p@host:5432/db"
    assert _normalize_url(url) == url


def test_type_name_detects_bool_before_int():
    assert _type_name(True) == "bool"
    assert _type_name(10) == "int"


def test_type_name_covers_common_types():
    assert _type_name("hola") == "string"
    assert _type_name(None) == "null"
    assert _type_name([1, 2]) == "array"
    assert _type_name({"a": 1}) == "object"
    assert _type_name(1.5) == "float"