import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
from ttx_dir.state_manager import StateManager
from ttx_dir.gemini_orchestrator import GeminiOrchestrator
from ttx_dir.msel_loader import load_scenario
from ttx_dir.ttx_engine import TTXEngine

def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env")
        sys.exit(1)

    # Configuration
    session_dir = Path("data/sessions")
    scenario_path = Path("data/scenarios/flood_scenario.json")
    
    # Initialization
    logging.basicConfig(level=logging.INFO)
    state_manager = StateManager(session_dir)
    orchestrator = GeminiOrchestrator(api_key)
    scenario_data = load_scenario(scenario_path)
    engine = TTXEngine(
        state_manager, orchestrator,
        scenario_data.turns, scenario_data.scenario_context
    )

    print("=== TTX-DIR Simulation ===")
    session_id = input("Enter session ID (e.g., test_01): ").strip()
    role = input("Enter your role (e.g., Public Works Director): ").strip()

    inject_text, state = engine.start_session(session_id, role)
    
    while not engine.is_exercise_complete(state):
        print(f"\n--- Turn {state.current_turn} ---")
        print(f"Inject: {inject_text}")
        
        player_input = input("\nYour Response: ").strip()
        if not player_input:
            print("Action required to continue.")
            continue
            
        print("\nProcessing actions and generating narrative...")
        narrative, next_inject, state = engine.process_turn(state, player_input)
        
        print(f"\nNarrative: {narrative}")
        if next_inject is not None:
            inject_text = next_inject

    print("\n=== Exercise Complete ===")
    print("Generating Hot Wash report...")
    hotwash = engine.run_hotwash(state)
    print(f"\nHot Wash Report:\n{hotwash}")

if __name__ == "__main__":
    main()
