import pytest
from unittest.mock import MagicMock
from ttx_dir.ttx_engine import TTXEngine
from ttx_dir.models import SessionState, InfrastructureStatus, MSELInject

@pytest.fixture
def mock_state_manager():
    m = MagicMock()
    m.create_session.return_value = SessionState(
        session_id="test",
        player_role="test",
        current_turn=1,
        scenario_context="test",
        infrastructure_status=InfrastructureStatus()
    )
    return m

@pytest.fixture
def mock_orchestrator():
    m = MagicMock()
    m.extract_actions.return_value = ["Action 1"]
    m.generate_narrative.return_value = "Narrative"
    return m

@pytest.fixture
def injects():
    return [
        MSELInject(turn=1, inject_text="Turn 1", infrastructure_updates={}),
        MSELInject(turn=2, inject_text="Turn 2", infrastructure_updates={"power": "Off"})
    ]

def test_engine_start_session(mock_state_manager, mock_orchestrator, injects):
    engine = TTXEngine(mock_state_manager, mock_orchestrator, injects)
    inject_text, state = engine.start_session("s1", "r1")
    assert inject_text == "Turn 1"
    assert state.session_id == "test"

def test_engine_process_turn(mock_state_manager, mock_orchestrator, injects):
    engine = TTXEngine(mock_state_manager, mock_orchestrator, injects)
    initial_state = mock_state_manager.create_session()
    
    # Mocking append_turn to simulate state progression
    mock_state_manager.append_turn.side_effect = lambda s, r: s.model_copy(update={"current_turn": s.current_turn + 1})

    narrative, next_inject, state = engine.process_turn(initial_state, "player input")
    
    assert narrative == "Narrative"
    assert next_inject == "Turn 2"
    assert state.current_turn == 2
    assert mock_orchestrator.extract_actions.called
    assert mock_orchestrator.generate_narrative.called

def test_is_exercise_complete(mock_state_manager, mock_orchestrator, injects):
    engine = TTXEngine(mock_state_manager, mock_orchestrator, injects)
    state = mock_state_manager.create_session()
    state.current_turn = 3
    assert engine.is_exercise_complete(state) is True
