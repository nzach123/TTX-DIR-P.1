import json
from typing import Any


def extraction_prompt(player_input: str) -> str:
    """Pass 1: Extract structured ICS actions from player input."""
    return f"""
You are an expert Incident Command System (ICS) evaluator.
Extract a list of specific ICS actions from the following player input.
Return ONLY a JSON list of strings.

Player Input: "{player_input}"

JSON Output:"""

def narrative_prompt(
    extracted_actions: list[str], 
    inject_text: str, 
    infrastructure: dict[str, Any], 
    turn_history: list[dict]
) -> str:
    """Pass 2: Generate narrative consequences based on actions and state."""
    history_str = "\n".join([f"Turn {t['turn']}: {t['player_raw_input']}" for t in turn_history[-2:]])
    infra_str = "\n".join([f"- {k}: {v}" for k, v in infrastructure.items()])
    
    return f"""
You are the Exercise Director for an emergency management tabletop exercise.
Generate a realistic narrative consequence for the following situation.

Scenario Inject: {inject_text}

Current Infrastructure Status:
{infra_str}

Player's Extracted ICS Actions:
{", ".join(extracted_actions)}

Recent History:
{history_str}

Provide a concise narrative response (2-3 paragraphs) describing the immediate results of these actions and the evolving situation.
Narrative:"""

def hotwash_prompt(full_session: dict) -> str:
    """Generate the After Action Report (AAR) / Hot Wash."""
    session_json = json.dumps(full_session, indent=2, default=str)
    return f"""
You are a senior emergency management evaluator.
Analyze the following tabletop exercise session and provide a formal After Action Report (AAR).
Grade the performance in:
1. Command & Control
2. Resource Management
3. Public Information

Session Data:
{session_json}

Provide a summary, grades (A-F), and recommendations.
Report:"""
