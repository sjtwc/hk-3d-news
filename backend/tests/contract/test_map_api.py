from pathlib import Path

import yaml

CONTRACT = Path(__file__).resolve().parents[3] / "specs" / "001-3d-news-geomap" / "contracts" / "openapi.yaml"


def test_contract_declares_required_paths() -> None:
    document = yaml.safe_load(CONTRACT.read_text())
    paths = document["paths"]
    for path in (
        "/districts",
        "/markers",
        "/districts/{code}",
        "/districts/{code}/articles",
        "/meta",
        "/reports",
        "/sources",
        "/ingestion/runs",
    ):
        assert path in paths


def test_admin_paths_require_bearer_auth() -> None:
    document = yaml.safe_load(CONTRACT.read_text())
    sources = document["paths"]["/sources"]
    assert sources["get"]["security"] == [{"bearerAuth": []}]
    assert document["components"]["securitySchemes"]["bearerAuth"]["scheme"] == "bearer"


def test_contract_is_openapi_31() -> None:
    document = yaml.safe_load(CONTRACT.read_text())
    assert document["openapi"] == "3.1.0"
