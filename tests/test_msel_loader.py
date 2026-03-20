import pytest
from pathlib import Path
from ttx_dir.msel_loader import load_scenario, get_inject

def test_load_scenario():
    path = Path("data/scenarios/flood_scenario.json")
    scenario = load_scenario(path)
    assert scenario["scenario_id"] == "ttx_flood_001"
    assert len(scenario["turns"]) == 4

def test_get_inject():
    path = Path("data/scenarios/flood_scenario.json")
    scenario = load_scenario(path)
    inject = get_inject(scenario["turns"], 2)
    assert inject.turn == 2
    assert "9 inches" in inject.inject_text

def test_get_inject_not_found():
    with pytest.raises(ValueError):
        get_inject([], 1)
