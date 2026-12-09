"""Integration tests for public routes, role-based auth, CRUD, and duplicate write safety."""

from starlette.testclient import TestClient

def test_public_root_and_health_endpoints(client: TestClient) -> None:
    root_res = client.get("/")
    assert root_res.status_code == 200
    assert "Cross-Stitch Catalog API" in root_res.json()["message"]

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "healthy"

def test_unauthenticated_and_member_role_boundaries(
    client: TestClient,
    member_headers: dict[str, str],
) -> None:
    # Unauthenticated requests receive 401 Problem Details
    unauth_res = client.get("/patterns")
    assert unauth_res.status_code == 401
    assert unauth_res.headers["content-type"].startswith("application/problem+json")
    assert unauth_res.headers["www-authenticate"] == "Bearer"

    # Member token can read patterns and floss
    assert client.get("/patterns", headers=member_headers).status_code == 200
    assert client.get("/floss", headers=member_headers).status_code == 200

    # Member token is forbidden (403) from creating or modifying resources
    forbidden_res = client.post(
        "/patterns",
        json={
            "title": "Blocked Pattern",
            "designer": "DMC",
            "fabric_count": 14,
            "grid_width": 100,
            "grid_height": 100,
        },
        headers=member_headers,
    )
    assert forbidden_res.status_code == 403
    assert forbidden_res.headers["content-type"].startswith("application/problem+json")

def test_duplicate_writes_return_409_and_leave_data_unchanged(
    client: TestClient,
    admin_headers: dict[str, str],
    member_headers: dict[str, str],
) -> None:
    # 1. Create initial floss entry
    floss_payload = {"dmc_code": "DMC 310", "color_name": "Black", "thread_owned": 3}
    assert client.post("/floss", json=floss_payload, headers=admin_headers).status_code == 201

    # Duplicate floss write fails with 409 and does not overwrite thread_owned
    dup_floss = client.post(
        "/floss",
        json={"dmc_code": "DMC 310", "color_name": "Black", "thread_owned": 99},
        headers=admin_headers,
    )
    assert dup_floss.status_code == 409
    assert dup_floss.headers["content-type"].startswith("application/problem+json")

    stored_floss = client.get("/floss", headers=member_headers).json()
    assert len(stored_floss) == 1
    assert stored_floss[0]["thread_owned"] == 3

    # 2. Create initial pattern entry
    pattern_payload = {
        "title": "Forest Owl",
        "designer": "Dimensions",
        "fabric_count": 14,
        "grid_width": 120,
        "grid_height": 150,
        "colors": ["DMC 310", "DMC 820"],
    }
    assert client.post("/patterns", json=pattern_payload, headers=admin_headers).status_code == 201

    # Duplicate pattern write fails with 409 and leaves stored pattern unchanged
    dup_pattern = client.post(
        "/patterns",
        json={**pattern_payload, "fabric_count": 32},
        headers=admin_headers,
    )
    assert dup_pattern.status_code == 409
    assert dup_pattern.headers["content-type"].startswith("application/problem+json")

    stored_patterns = client.get("/patterns", headers=member_headers).json()
    assert len(stored_patterns) == 1
    assert stored_patterns[0]["fabric_count"] == 14

def test_full_crud_and_shopping_list_workflow(
    client: TestClient,
    admin_headers: dict[str, str],
    member_headers: dict[str, str],
) -> None:
    # Add floss stash
    f_res = client.post(
        "/floss",
        json={"dmc_code": "DMC 310", "color_name": "Black", "thread_owned": 2},
        headers=admin_headers,
    )
    assert f_res.status_code == 201
    floss_id = f_res.json()["id"]

    # Update floss thread
    f_upd = client.put(
        f"/floss/{floss_id}",
        json={"dmc_code": "DMC 310", "color_name": "Black", "thread_owned": 1},
        headers=admin_headers,
    )
    assert f_upd.status_code == 200
    assert f_upd.json()["thread_owned"] == 1

    # Create pattern
    p_res = client.post(
        "/patterns",
        json={
            "title": "Starry Night",
            "designer": "Dimensions",
            "fabric_count": 14,
            "grid_width": 200,
            "grid_height": 250,
            "colors": ["DMC 310", "DMC 820"],
        },
        headers=admin_headers,
    )
    assert p_res.status_code == 201
    pattern_id = p_res.json()["id"]

    # Member checks shopping list
    shop_res = client.get(f"/patterns/{pattern_id}/shopping-list", headers=member_headers)
    assert shop_res.status_code == 200
    assert shop_res.json()["ready_to_stitch"] is False
    assert shop_res.json()["need_to_buy"] == ["DMC 820"]

    # Admin updates and deletes pattern
    p_upd = client.put(
        f"/patterns/{pattern_id}",
        json={
            "title": "Starry Night Updated",
            "designer": "Dimensions",
            "fabric_count": 16,
            "grid_width": 200,
            "grid_height": 250,
            "colors": ["DMC 310"],
        },
        headers=admin_headers,
    )
    assert p_upd.status_code == 200
    assert p_upd.json()["fabric_count"] == 16

    assert client.delete(f"/patterns/{pattern_id}", headers=admin_headers).status_code == 204
    assert client.get(f"/patterns/{pattern_id}", headers=member_headers).status_code == 404
