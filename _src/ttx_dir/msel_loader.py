import json
from pathlib import Path
from typing import List, Dict, Any
from ttx_dir.models import MSELInject

def load_scenario(path: Path) -> Dict[str, Any]:
    """Load the MSEL scenario from a JSON file."""
    if not path.exists():
        raise FileNotFoundError(f"Scenario not found at {path}")
    
    with open(path, "r") as f:
        data = json.load(f)
    
    # Simple validation of turns
    turns = []
    for t in data.get("turns", []):
        turns.append(MSELInject.model_validate(t))
    
    data["turns"] = turns
    return data

def get_inject(injects: List[MSELInject], turn: int) -> MSELInject:
    """Return the inject for the given turn."""
    for inject in injects:
        if inject.turn == turn:
            return inject
    raise ValueError(f"No inject found for turn {turn}")
