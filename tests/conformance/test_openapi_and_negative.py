"""Conformance tests for the OpenAPI specification, security schemes, and Problem Details."""

import pytest
from openapi_spec_validator import validate
from starlette.testclient import TestClient

def test_openapi_document_is_valid_and_declares_all_status_codes(client: TestClient) -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    spec = response.json()
    validate(spec)

    # Confirm BearerAuthentication security scheme is published
    scheme = spec["components"]["securitySchemes"]["BearerAuthentication"]
    assert scheme["type"] == "http"
    assert scheme["scheme"] == "bearer"

    # Confirm 404 and 409 responses are documented across operations
    paths = spec["paths"]
    expected_statuses = {
        "/": {"get": {"200"}},
        "/health": {"get": {"200"}},
        "/patterns": {"get": {"200", "401"}, "post": {"201", "401", "403", "409", "422"}},
        "/patterns/{pattern_id}": {
            "get": {"200", "401", "404", "422"},
            "put": {"200", "401", "403", "404", "409", "422"},
            "delete": {"204", "401", "403", "404", "422"},
        },
        "/patterns/{pattern_id}/shopping-list": {"get": {"200", "401", "404", "422"}},
        "/floss": {"get": {"200", "401"}, "post": {"201", "401", "403", "409", "422"}},
        "/floss/{floss_id}": {
            "get": {"200", "401", "404", "422"},
            "put": {"200", "401", "403", "404", "409", "422"},
        },
    }

    for path, operations in expected_statuses.items():
        assert path in paths
        for method, statuses in operations.items():
            documented = set(paths[path][method]["responses"])
            assert statuses <= documented

@pytest.mark.parametrize(
    "path",
    ["/patterns/9999", "/patterns/9999/shopping-list", "/floss/9999"],
)
def test_missing_resources_return_404_problem_details(
    client: TestClient,
    member_headers: dict[str, str],
    path: str,
) -> None:
    response = client.get(path, headers=member_headers)
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    body = response.json()
    assert {"type", "title", "status", "detail", "instance"} <= set(body)

def test_extra_unknown_json_fields_return_422_problem_details(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    response = client.post(
        "/patterns",
        json={
            "title": "Extra Field Test",
            "designer": "Dimensions",
            "fabric_count": 14,
            "grid_width": 100,
            "grid_height": 100,
            "unexpected_field": "should_fail",
        },
        headers=admin_headers,
    )
    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["errors"]
