import pytest
from pathlib import Path
from unittest.mock import MagicMock
from ttx_dir.models import SessionState, InfrastructureStatus, MSELInject


@pytest.fixture
def session_dir(tmp_path):
    """Temporary session directory for state manager tests."""
    d = tmp_path / "sessions"
    d.mkdir()
    return d


@pytest.fixture
def mock_state_manager():
    """Mock StateManager with a default session."""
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
    """Mock GeminiOrchestrator with default responses."""
    m = MagicMock()
    m.extract_actions.return_value = ["Action 1"]
    m.generate_narrative.return_value = "Narrative"
    return m


@pytest.fixture
def sample_injects():
    """Standard 2-turn inject list for engine tests."""
    return [
        MSELInject(turn=1, inject_text="Turn 1", infrastructure_updates={}),
        MSELInject(turn=2, inject_text="Turn 2", infrastructure_updates={"power": "Off"})
    ]


@pytest.fixture
def project_root():
    """Return the project root directory (repository root)."""
    return Path(__file__).parent.parent
