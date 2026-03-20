import pytest
from unittest.mock import MagicMock
from ttx_dir.ttx_engine import TTXEngine
from ttx_dir.models import SessionState, InfrastructureStatus, MSELInject


def test_engine_start_session(mock_state_manager, mock_orchestrator, sample_injects):
    engine = TTXEngine(
        mock_state_manager, mock_orchestrator,
        sample_injects, "Test scenario context."
    )
    inject_text, state = engine.start_session("s1", "r1")
    assert inject_text == "Turn 1"
    assert state.session_id == "test"
    mock_state_manager.create_session.assert_called_with("s1", "r1", "Test scenario context.")

def test_engine_process_turn(mock_state_manager, mock_orchestrator, sample_injects):
    engine = TTXEngine(
        mock_state_manager, mock_orchestrator,
        sample_injects, "Test context."
    )
    initial_state = mock_state_manager.create_session()
    
    # Mocking append_turn to simulate state progression
    mock_state_manager.append_turn.side_effect = lambda s, r: s.model_copy(update={"current_turn": s.current_turn + 1})

    narrative, next_inject, state = engine.process_turn(initial_state, "player input")
    
    assert narrative == "Narrative"
    assert next_inject == "Turn 2"
    assert state.current_turn == 2
    assert mock_orchestrator.extract_actions.called
    assert mock_orchestrator.generate_narrative.called

def test_is_exercise_complete(mock_state_manager, mock_orchestrator, sample_injects):
    engine = TTXEngine(mock_state_manager, mock_orchestrator, sample_injects)
    state = mock_state_manager.create_session()
    state.current_turn = 3
    assert engine.is_exercise_complete(state) is True

def test_apply_updates_validates_via_pydantic(mock_state_manager, mock_orchestrator, sample_injects):
    """Verify that _apply_updates goes through Pydantic validation."""
    engine = TTXEngine(mock_state_manager, mock_orchestrator, sample_injects)
    state = SessionState(
        session_id="test",
        player_role="test",
        current_turn=1,
        scenario_context="test",
        infrastructure_status=InfrastructureStatus()
    )
    engine._apply_updates(state, {"power": "Offline", "generators_fuel": 50})
    assert state.infrastructure_status.power == "Offline"
    assert state.infrastructure_status.generators_fuel == 50

def test_apply_updates_rejects_invalid_fuel(mock_state_manager, mock_orchestrator, sample_injects):
    """Verify that _apply_updates rejects invalid values via Pydantic."""
    engine = TTXEngine(mock_state_manager, mock_orchestrator, sample_injects)
    state = SessionState(
        session_id="test",
        player_role="test",
        current_turn=1,
        scenario_context="test",
        infrastructure_status=InfrastructureStatus()
    )
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        engine._apply_updates(state, {"generators_fuel": 200})  # exceeds le=100
