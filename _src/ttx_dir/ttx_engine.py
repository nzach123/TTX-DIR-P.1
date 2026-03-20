import logging
from typing import Any
from ttx_dir.models import SessionState, TurnRecord, MSELInject, InfrastructureStatus
from ttx_dir.state_manager import StateManager
from ttx_dir.gemini_orchestrator import GeminiOrchestrator
from ttx_dir.msel_loader import get_inject

logger = logging.getLogger(__name__)

class TTXEngine:
    def __init__(
        self, 
        state_manager: StateManager, 
        orchestrator: GeminiOrchestrator,
        msel_injects: list[MSELInject],
        scenario_context: str = ""
    ):
        self.state_manager = state_manager
        self.orchestrator = orchestrator
        self.msel_injects = msel_injects
        self.scenario_context = scenario_context

    def start_session(self, session_id: str, player_role: str) -> tuple[str, SessionState]:
        """Initialize a new session and return the first inject."""
        state = self.state_manager.create_session(
            session_id, player_role, self.scenario_context
        )
        
        # Get Turn 1 inject
        inject = get_inject(self.msel_injects, 1)
        return inject.inject_text, state

    def process_turn(self, state: SessionState, player_input: str) -> tuple[str, str | None, SessionState]:
        """Process player input for the current turn."""
        current_turn = state.current_turn
        inject = get_inject(self.msel_injects, current_turn)
        
        # Pass 1: Extract actions
        extracted_actions = self.orchestrator.extract_actions(player_input)
        
        # Pass 2: Generate narrative
        narrative = self.orchestrator.generate_narrative(
            extracted_actions, 
            inject.inject_text, 
            state.infrastructure_status.model_dump(),
            [t.model_dump() for t in state.turn_history]
        )
        
        # Update state
        record = TurnRecord(
            turn=current_turn,
            inject_delivered=inject.inject_text,
            player_raw_input=player_input,
            extracted_ics_actions=extracted_actions
        )
        state = self.state_manager.append_turn(state, record)
        
        # Prepare next inject if any
        next_inject_text = None
        if not self.is_exercise_complete(state):
            next_inject = get_inject(self.msel_injects, state.current_turn)
            next_inject_text = next_inject.inject_text
            # Apply infrastructure updates from NEXT turn to current state
            self._apply_updates(state, next_inject.infrastructure_updates)
            self.state_manager.save_session(state)
            
        return narrative, next_inject_text, state

    def _apply_updates(self, state: SessionState, updates: dict[str, Any]) -> None:
        """Apply infrastructure updates with Pydantic validation."""
        if not updates:
            return
        current_data = state.infrastructure_status.model_dump()
        current_data.update(updates)
        state.infrastructure_status = InfrastructureStatus.model_validate(current_data)

    def is_exercise_complete(self, state: SessionState) -> bool:
        """Check if the scenario is complete (all turns processed)."""
        return state.current_turn > len(self.msel_injects)

    def run_hotwash(self, state: SessionState) -> str:
        """Generate the final report."""
        return self.orchestrator.generate_hotwash(state.model_dump())
