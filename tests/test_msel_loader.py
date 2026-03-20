import pytest
from pathlib import Path
from ttx_dir.msel_loader import load_scenario, get_inject
from ttx_dir.models import Scenario

def test_load_scenario(project_root):
    path = project_root / "data" / "scenarios" / "flood_scenario.json"
    scenario = load_scenario(path)
    assert isinstance(scenario, Scenario)
    assert scenario.scenario_id == "ttx_flood_001"
    assert len(scenario.turns) == 4

def test_load_scenario_returns_typed_model(project_root):
    path = project_root / "data" / "scenarios" / "flood_scenario.json"
    scenario = load_scenario(path)
    assert scenario.scenario_context == "Severe regional flooding, ICS structure active."
    assert scenario.turns[1].infrastructure_updates["generators_fuel"] == 60

def test_get_inject(project_root):
    path = project_root / "data" / "scenarios" / "flood_scenario.json"
    scenario = load_scenario(path)
    inject = get_inject(scenario.turns, 2)
    assert inject.turn == 2
    assert "9 inches" in inject.inject_text

def test_get_inject_not_found():
    with pytest.raises(ValueError):
        get_inject([], 1)

def test_load_scenario_not_found():
    with pytest.raises(FileNotFoundError):
        load_scenario(Path("/nonexistent/scenario.json"))
