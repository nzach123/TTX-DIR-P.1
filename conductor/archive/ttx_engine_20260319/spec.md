# Specification: Build core TTX engine and Gemini-driven dual-pass simulation

## Objective
Implement the core engine for the TTX-DIR simulator, including the dual-pass Gemini integration for action extraction and narrative generation, state management, and the initial flood scenario.

## Scope
- **Data Models:** Pydantic models for SessionState, TurnRecord, InfrastructureStatus, etc.
- **State Manager:** JSON-based persistence for exercise sessions.
- **Gemini Orchestrator:** Integration with Google Gemini API for dual-pass processing.
- **TTX Engine:** The main controller managing turn progression and component coordination.
- **MSEL Loader:** Loading and delivering scenario injects.
- **CLI Interface:** A basic functional view for interacting with the engine.

## Tech Stack
- Python 3.11+
- Pydantic v2
- Google Generative AI SDK (`google-genai`)
- FastAPI (scaffolding for future API layer)
- Pytest (TDD)

## Key Components
- `models.py`: Data structures.
- `state_manager.py`: Persistence logic.
- `gemini_orchestrator.py`: AI service layer.
- `ttx_engine.py`: Main game loop.
- `msel_loader.py`: Scenario data handling.
- `cli_interface.py`: User interaction.
