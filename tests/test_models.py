import pytest
from pydantic import ValidationError
from ttx_dir.models import InfrastructureStatus, TurnRecord, SessionState, MSELInject

def test_msel_inject_creation():
    inject = MSELInject(
        turn=2,
        inject_text="9 inches of rain...",
        infrastructure_updates={"power": "Offline"}
    )
    assert inject.turn == 2
    assert inject.infrastructure_updates["power"] == "Offline"

def test_session_state_creation():
    state = SessionState(
        session_id="test_001",
        player_role="Public Works Director",
        current_turn=1,
        scenario_context="Flood scenario.",
        infrastructure_status=InfrastructureStatus()
    )
    assert state.session_id == "test_001"
    assert state.infrastructure_status.power == "Online"
    assert len(state.turn_history) == 0

def test_session_state_turn_validation():
    with pytest.raises(ValidationError):
        # turn must be between 1 and 4 (from implementation_plan)
        SessionState(
            session_id="test",
            player_role="test",
            current_turn=5,
            scenario_context="test",
            infrastructure_status=InfrastructureStatus()
        )

def test_infrastructure_status_creation():
    status = InfrastructureStatus(
        power="Online",
        water_distribution="Nominal",
        generators_fuel=100,
        stormwater_status="Normal",
        wells_status="Normal"
    )
    assert status.power == "Online"
    assert status.generators_fuel == 100

def test_infrastructure_status_serialization():
    status = InfrastructureStatus(
        power="Offline",
        water_distribution="Reduced",
        generators_fuel=50,
        stormwater_status="Alert",
        wells_status="Contaminated"
    )
    data = status.model_dump()
    assert data["power"] == "Offline"
    assert data["generators_fuel"] == 50
    
    new_status = InfrastructureStatus.model_validate(data)
    assert new_status == status

def test_turn_record_creation():
    record = TurnRecord(
        turn=1,
        inject_delivered="Flood watch issued.",
        player_raw_input="I notify the team.",
        extracted_ics_actions=["Notify Response Team", "Activate EOC"]
    )
    assert record.turn == 1
    assert "EOC" in record.extracted_ics_actions[1]

def test_turn_record_validation():
    with pytest.raises(ValidationError):
        # turn must be positive (implied by design doc logic)
        TurnRecord(
            turn=0,
            inject_delivered="...",
            player_raw_input="...",
            extracted_ics_actions=[]
        )
