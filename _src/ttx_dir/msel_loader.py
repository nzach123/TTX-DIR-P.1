import json
from pathlib import Path
from ttx_dir.models import MSELInject, Scenario


def load_scenario(path: Path) -> Scenario:
    """Load and validate an MSEL scenario from a JSON file.

    Args:
        path: Path to the scenario JSON file.

    Returns:
        A validated Scenario model instance.

    Raises:
        FileNotFoundError: If the scenario file does not exist.
    """
    if not path.exists():
        raise FileNotFoundError(f"Scenario not found at {path}")
    
    with open(path, "r") as f:
        data = json.load(f)
    
    return Scenario.model_validate(data)


def get_inject(injects: list[MSELInject], turn: int) -> MSELInject:
    """Return the inject for the given turn.

    Args:
        injects: List of MSEL inject objects.
        turn: The turn number to look up.

    Returns:
        The matching MSELInject.

    Raises:
        ValueError: If no inject exists for the given turn.
    """
    for inject in injects:
        if inject.turn == turn:
            return inject
    raise ValueError(f"No inject found for turn {turn}")
