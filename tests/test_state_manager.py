import pytest
import json
from pathlib import Path
from ttx_dir.state_manager import StateManager
from ttx_dir.models import SessionState, InfrastructureStatus, TurnRecord

@pytest.fixture
def session_dir(tmp_path):
    d = tmp_path / "sessions"
    d.mkdir()
    return d

def test_create_session(session_dir):
    manager = StateManager(session_dir)
    state = manager.create_session(
        session_id="session_1",
        player_role="Incident Commander",
        scenario_context="Testing context."
    )
    assert state.session_id == "session_1"
    assert state.player_role == "Incident Commander"
    assert (session_dir / "session_1.json").exists()

def test_load_session(session_dir):
    manager = StateManager(session_dir)
    # Manually create a file
    session_file = session_dir / "test_load.json"
    data = {
        "session_id": "test_load",
        "player_role": "test",
        "current_turn": 1,
        "scenario_context": "test",
        "infrastructure_status": {
            "power": "Online",
            "water_distribution": "Nominal",
            "generators_fuel": 100,
            "stormwater_status": "Normal",
            "wells_status": "Normal"
        },
        "turn_history": []
    }
    session_file.write_text(json.dumps(data))
    
    state = manager.load_session("test_load")
    assert state.session_id == "test_load"

def test_save_session(session_dir):
    manager = StateManager(session_dir)
    state = manager.create_session("save_me", "role", "context")
    state.current_turn = 2
    manager.save_session(state)
    
    # Reload and check
    reloaded = manager.load_session("save_me")
    assert reloaded.current_turn == 2

def test_append_turn(session_dir):
    manager = StateManager(session_dir)
    state = manager.create_session("append", "role", "context")
    record = TurnRecord(
        turn=1,
        inject_delivered="...",
        player_raw_input="...",
        extracted_ics_actions=[]
    )
    new_state = manager.append_turn(state, record)
    assert len(new_state.turn_history) == 1
    assert new_state.current_turn == 2
    
    # Check disk
    reloaded = manager.load_session("append")
    assert len(reloaded.turn_history) == 1
