"""Ensure the running application exposes the contract paths."""

from pathlib import Path

import yaml

from geo_news.api.main import create_app

CONTRACT = Path(__file__).resolve().parents[3] / "specs" / "001-3d-news-geomap" / "contracts" / "openapi.yaml"


def test_application_matches_contract_paths() -> None:
    contract = yaml.safe_load(CONTRACT.read_text())
    contract_paths = {f"/api/v1{path}" for path in contract["paths"]}
    app_paths = set(create_app().openapi()["paths"])
    missing = contract_paths - app_paths
    assert not missing, f"Application is missing contract paths: {sorted(missing)}"
