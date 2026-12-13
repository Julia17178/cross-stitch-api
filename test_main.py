import time
import pytest
from fastapi.testclient import TestClient
from app.main import app, init_app_state

client = TestClient(app)
ADMIN_HEADERS = {"Authorization": "Bearer admin-demo-token"}


@pytest.fixture(autouse=True)
def clear_mock_database():
    init_app_state(app)


def test_create_valid_pattern_success():
    payload = {
        "title": "Starry Night",
        "designer": "Dimensions",
        "fabric_count": 14,
        "grid_width": 200,
        "grid_height": 250,
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 201
    assert response.json()["id"] == 1


def test_create_pattern_minimum_boundary_title():
    payload = {
        "title": "A",
        "designer": "DMC",
        "fabric_count": 16,
        "grid_width": 50,
        "grid_height": 50,
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 201


def test_create_pattern_invalid_empty_title():
    payload = {
        "title": "",
        "designer": "Classic Stitches",
        "fabric_count": 14,
        "grid_width": 100,
        "grid_height": 100,
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 422


def test_create_duplicate_pattern_conflict():
    payload = {
        "title": "Autumn Foliage",
        "designer": "Mirabilia",
        "fabric_count": 32,
        "grid_width": 180,
        "grid_height": 220,
    }
    response1 = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response1.status_code == 201

    response2 = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response2.status_code == 409
    assert "already registered" in response2.json()["detail"]


def test_create_pattern_invalid_negative_fabric_count():
    payload = {
        "title": "Midnight Cats",
        "designer": "Stitch Wizards",
        "fabric_count": -14,
        "grid_width": 120,
        "grid_height": 120,
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 422


def test_create_pattern_boundary_zero_fabric_count():
    payload = {
        "title": "Summer Meadow",
        "designer": "DMC Labs",
        "fabric_count": 0,
        "grid_width": 150,
        "grid_height": 150,
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 422


def test_create_pattern_with_valid_colors():
    payload = {
        "title": "Enchanted Forest",
        "designer": "Barbara Ana",
        "fabric_count": 14,
        "grid_width": 120,
        "grid_height": 140,
        "colors": ["DMC 310", "DMC 666", "DMC 700", "DMC 939", "DMC White"],
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 201
    assert "colors" in response.json()
    assert len(response.json()["colors"]) == 5


def test_create_pattern_maximum_boundary_colors():
    twenty_colors = [f"DMC Color {i}" for i in range(1, 21)]
    payload = {
        "title": "Massive Masterpiece",
        "designer": "Long Dog Sampler",
        "fabric_count": 18,
        "grid_width": 300,
        "grid_height": 300,
        "colors": twenty_colors,
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 201
    assert len(response.json()["colors"]) == 20


def test_create_pattern_invalid_max_colors_violation():
    twenty_one_colors = [f"DMC Color {i}" for i in range(1, 22)]
    payload = {
        "title": "Too Many Colors",
        "designer": "Stitch Wizards",
        "fabric_count": 14,
        "grid_width": 100,
        "grid_height": 100,
        "colors": twenty_one_colors,
    }
    response = client.post("/patterns", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 422


def test_hw6_list_all_patterns_functional():
    seed_payload = {
        "title": "Autumn Leaf",
        "designer": "Barbara Ana",
        "fabric_count": 14,
        "grid_width": 100,
        "grid_height": 100,
    }
    client.post("/patterns", json=seed_payload, headers=ADMIN_HEADERS)
    response = client.get("/patterns", headers=ADMIN_HEADERS)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_hw6_list_patterns_load_performance_threshold():
    start_time = time.time()

    for _ in range(10):
        response = client.get("/patterns", headers=ADMIN_HEADERS)
        assert response.status_code == 200

    end_time = time.time()
    total_elapsed_ms = (end_time - start_time) * 1000

    assert total_elapsed_ms < 250, f"Failed: Took {total_elapsed_ms:.2f}ms"


def test_fabric_calculator_is_hidden_by_default():
    response = client.get("/patterns/fabric-calculator")
    assert response.status_code == 404
    assert response.json()["detail"] == "Feature flag 'ENABLE_FABRIC_CALCULATOR' is disabled."


def test_stitch_timer_disabled_by_default():
    response = client.get("/patterns/stitch-timer")
    assert response.status_code == 404
    assert response.json()["detail"] == "Feature flag 'ENABLE_STITCH_TIMER' is disabled."
