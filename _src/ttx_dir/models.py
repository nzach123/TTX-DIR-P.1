from typing import List, Dict
from pydantic import BaseModel, Field

class InfrastructureStatus(BaseModel):
    power: str = "Online"
    water_distribution: str = "Nominal"
    generators_fuel: int = Field(100, ge=0, le=100)
    stormwater_status: str = "Normal"
    wells_status: str = "Normal"

class TurnRecord(BaseModel):
    turn: int = Field(..., gt=0)
    inject_delivered: str
    player_raw_input: str
    extracted_ics_actions: List[str] = Field(default_factory=list)

class MSELInject(BaseModel):
    turn: int = Field(..., gt=0)
    inject_text: str
    infrastructure_updates: Dict[str, str] = Field(default_factory=dict)

class SessionState(BaseModel):
    session_id: str
    player_role: str
    current_turn: int = Field(1, ge=1, le=4)
    scenario_context: str
    infrastructure_status: InfrastructureStatus
    turn_history: List[TurnRecord] = Field(default_factory=list)
