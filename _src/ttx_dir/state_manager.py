import os
import json
import logging
from pathlib import Path
from typing import Optional
from ttx_dir.models import SessionState, TurnRecord, InfrastructureStatus

logger = logging.getLogger(__name__)

class StateManager:
    def __init__(self, session_dir: Path):
        self.session_dir = Path(session_dir)
        self.session_dir.mkdir(parents=True, exist_ok=True)

    def _get_path(self, session_id: str) -> Path:
        return self.session_dir / f"{session_id}.json"

    def create_session(self, session_id: str, player_role: str, scenario_context: str) -> SessionState:
        state = SessionState(
            session_id=session_id,
            player_role=player_role,
            current_turn=1,
            scenario_context=scenario_context,
            infrastructure_status=InfrastructureStatus()
        )
        self.save_session(state)
        return state

    def load_session(self, session_id: str) -> SessionState:
        path = self._get_path(session_id)
        if not path.exists():
            raise FileNotFoundError(f"Session {session_id} not found at {path}")
        
        with open(path, "r") as f:
            data = json.load(f)
        
        return SessionState.model_validate(data)

    def save_session(self, state: SessionState) -> None:
        path = self._get_path(state.session_id)
        tmp_path = path.with_suffix(".tmp")
        
        # Atomic write: write to temp file, then rename
        with open(tmp_path, "w") as f:
            f.write(state.model_dump_json(indent=2))
        
        # Ensure OS flushes to disk
        os.replace(tmp_path, path)
        logger.debug(f"Saved session {state.session_id} to {path}")

    def append_turn(self, state: SessionState, record: TurnRecord) -> SessionState:
        state.turn_history.append(record)
        state.current_turn += 1
        self.save_session(state)
        return state
