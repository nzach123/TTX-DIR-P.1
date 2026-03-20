import logging
from typing import List, Tuple, Optional
from ttx_dir.models import SessionState, TurnRecord, MSELInject
from ttx_dir.state_manager import StateManager
from ttx_dir.gemini_orchestrator import GeminiOrchestrator
from ttx_dir.msel_loader import get_inject

logger = logging.getLogger(__name__)

class TTXEngine:
    def __init__(
        self, 
        state_manager: StateManager, 
        orchestrator: GeminiOrchestrator,
        msel_injects: List[MSELInject]
    ):
        self.state_manager = state_manager
        self.orchestrator = orchestrator
        self.msel_injects = msel_injects

    def start_session(self, session_id: str, player_role: str) -> Tuple[str, SessionState]:
        """Initialize a new session and return the first inject."""
        scenario_context = "Flood emergency in progress." # Hardcoded for MVP
        state = self.state_manager.create_session(session_id, player_role, scenario_context)
        
        # Get Turn 1 inject
        inject = get_inject(self.msel_injects, 1)
        return inject.inject_text, state

    def process_turn(self, state: SessionState, player_input: str) -> Tuple[str, Optional[str], SessionState]:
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

    def _apply_updates(self, state: SessionState, updates: dict):
        for key, value in updates.items():
            if hasattr(state.infrastructure_status, key):
                setattr(state.infrastructure_status, key, value)

    def is_exercise_complete(self, state: SessionState) -> bool:
        """Check if the 4-turn scenario is complete."""
        return state.current_turn > len(self.msel_injects)

    def run_hotwash(self, state: SessionState) -> str:
        """Generate the final report."""
        return self.orchestrator.generate_hotwash(state.model_dump())
