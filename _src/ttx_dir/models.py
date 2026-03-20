from typing import Any
from pydantic import BaseModel, Field


class InfrastructureStatus(BaseModel):
    """Current state of infrastructure systems in the exercise."""
    power: str = "Online"
    water_distribution: str = "Nominal"
    generators_fuel: int = Field(100, ge=0, le=100)
    stormwater_status: str = "Normal"
    wells_status: str = "Normal"


class TurnRecord(BaseModel):
    """Record of a single turn's input and extracted actions."""
    turn: int = Field(..., gt=0)
    inject_delivered: str
    player_raw_input: str
    extracted_ics_actions: list[str] = Field(default_factory=list)


class MSELInject(BaseModel):
    """A single MSEL inject for a given turn."""
    turn: int = Field(..., gt=0)
    inject_text: str
    infrastructure_updates: dict[str, Any] = Field(default_factory=dict)


class SessionState(BaseModel):
    """Full state of an exercise session."""
    session_id: str
    player_role: str
    current_turn: int = Field(1, ge=1)
    scenario_context: str
    infrastructure_status: InfrastructureStatus
    turn_history: list[TurnRecord] = Field(default_factory=list)


class Scenario(BaseModel):
    """Top-level MSEL scenario structure."""
    scenario_id: str
    scenario_context: str
    default_infrastructure: dict[str, Any] = Field(default_factory=dict)
    turns: list[MSELInject] = Field(default_factory=list)
