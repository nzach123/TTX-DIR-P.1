import pytest
from unittest.mock import MagicMock, patch
from ttx_dir.gemini_orchestrator import GeminiOrchestrator

@pytest.fixture
def mock_genai_client():
    with patch("ttx_dir.gemini_orchestrator.genai.Client") as mock:
        yield mock.return_value

@pytest.fixture
def orchestrator(mock_genai_client):
    return GeminiOrchestrator(api_key="test-key", model="gemini-2.0-flash")

def test_empty_api_key_raises():
    with pytest.raises(ValueError, match="GEMINI_API_KEY is required"):
        GeminiOrchestrator(api_key="")

def test_extract_actions_success(mock_genai_client, orchestrator):
    mock_response = MagicMock()
    mock_response.text = '["Action 1", "Action 2"]'
    mock_genai_client.models.generate_content.return_value = mock_response
    
    actions = orchestrator.extract_actions("Some input")
    assert actions == ["Action 1", "Action 2"]
    assert mock_genai_client.models.generate_content.called

def test_generate_narrative_success(mock_genai_client, orchestrator):
    mock_response = MagicMock()
    mock_response.text = "This is a narrative."
    mock_genai_client.models.generate_content.return_value = mock_response
    
    narrative = orchestrator.generate_narrative(
        ["Action"], "Inject", {"p": "O"}, [{"turn": 1, "player_raw_input": "i"}]
    )
    assert narrative == "This is a narrative."

def test_extract_actions_retry_on_invalid_json(mock_genai_client, orchestrator):
    mock_response_invalid = MagicMock()
    mock_response_invalid.text = "Not JSON"
    mock_response_valid = MagicMock()
    mock_response_valid.text = '["Fixed"]'
    
    mock_genai_client.models.generate_content.side_effect = [
        mock_response_invalid,
        mock_response_valid
    ]
    
    actions = orchestrator.extract_actions("Some input")
    assert actions == ["Fixed"]
    assert mock_genai_client.models.generate_content.call_count == 2

