import pytest
from unittest.mock import MagicMock
from app.core.exceptions import ResourceNotFoundError
from app.schemas.schemas import PatternCreate
from app.services.pattern_service import InMemoryPatternService

@pytest.fixture
def mock_floss_service():
    return MagicMock()

@pytest.fixture
def pattern_service(mock_floss_service):
    return InMemoryPatternService(floss_service=mock_floss_service)

def test_shopping_list_all_colors_owned(pattern_service, mock_floss_service):
    mock_floss_service.get_all.return_value = [
        {"id": 1, "dmc_code": "DMC 310", "color_name": "Black", "thread_owned": 3},
        {"id": 2, "dmc_code": "DMC 820", "color_name": "Royal Blue", "thread_owned": 1},
    ]
    pattern = pattern_service.create(
        PatternCreate(
            title="Ocean Wave",
            designer="Stitch Studio",
            fabric_count=14,
            grid_width=100,
            grid_height=100,
            colors=["DMC 310", "DMC 820"],
        )
    )

    result = pattern_service.get_shopping_list(pattern["id"])

    assert result["pattern_id"] == pattern["id"]
    assert result["title"] == "Ocean Wave"
    assert result["ready_to_stitch"] is True
    assert result["already_have"] == [
        {"dmc_code": "DMC 310", "thread_left": 3},
        {"dmc_code": "DMC 820", "thread_left": 1},
    ]
    assert result["need_to_buy"] == []

def test_shopping_list_all_colors_owned_different_pattern(pattern_service, mock_floss_service):
    mock_floss_service.get_all.return_value = [
        {"id": 1, "dmc_code": "DMC 666", "color_name": "Bright Red", "thread_owned": 5},
    ]
    pattern = pattern_service.create(
        PatternCreate(
            title="Red Heart",
            designer="Stitch Studio",
            fabric_count=16,
            grid_width=50,
            grid_height=50,
            colors=["DMC 666"],
        )
    )

    result = pattern_service.get_shopping_list(pattern["id"])

    assert result["ready_to_stitch"] is True
    assert len(result["already_have"]) == 1
    assert result["need_to_buy"] == []

def test_shopping_list_partial_colors_owned(pattern_service, mock_floss_service):
    mock_floss_service.get_all.return_value = [
        {"id": 1, "dmc_code": "DMC 310", "color_name": "Black", "thread_owned": 2},
    ]
    pattern = pattern_service.create(
        PatternCreate(
            title="Starry Sky",
            designer="Crafty Co",
            fabric_count=14,
            grid_width=120,
            grid_height=120,
            colors=["DMC 310", "DMC 725"],
        )
    )

    result = pattern_service.get_shopping_list(pattern["id"])

    assert result["ready_to_stitch"] is False
    assert result["already_have"] == [{"dmc_code": "DMC 310", "thread_left": 2}]
    assert result["need_to_buy"] == ["DMC 725"]

def test_shopping_list_zero_thread_owned_treated_as_missing(pattern_service, mock_floss_service):
    mock_floss_service.get_all.return_value = [
        {"id": 1, "dmc_code": "DMC 310", "color_name": "Black", "thread_owned": 0},
    ]
    pattern = pattern_service.create(
        PatternCreate(
            title="Empty Spool",
            designer="Crafty Co",
            fabric_count=14,
            grid_width=80,
            grid_height=80,
            colors=["DMC 310"],
        )
    )

    result = pattern_service.get_shopping_list(pattern["id"])

    assert result["ready_to_stitch"] is False
    assert result["already_have"] == []
    assert result["need_to_buy"] == ["DMC 310"]

def test_shopping_list_pattern_not_found(pattern_service):
    with pytest.raises(ResourceNotFoundError):
        pattern_service.get_shopping_list(999)

def test_shopping_list_negative_thread_owned(pattern_service, mock_floss_service):
    mock_floss_service.get_all.return_value = [
        {"id": 1, "dmc_code": "DMC 310", "color_name": "Black", "thread_owned": -1},
    ]
    pattern = pattern_service.create(
        PatternCreate(
            title="Negative Stash",
            designer="Crafty Co",
            fabric_count=14,
            grid_width=80,
            grid_height=80,
            colors=["DMC 310"],
        )
    )

    result = pattern_service.get_shopping_list(pattern["id"])

    assert result["ready_to_stitch"] is False
    assert result["need_to_buy"] == ["DMC 310"]
