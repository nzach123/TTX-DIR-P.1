# TTX-DIR-P.1 — Technical Implementation Plan

An AI-driven tabletop exercise (TTX) simulator for emergency management training. The system uses Google Gemini's API in a dual-pass architecture to (1) extract structured ICS actions from free-form player input and (2) generate dynamic narrative consequences. A turn-based MSEL (Master Scenario Events List) drives a 4-turn flood scenario, culminating in an automated After Action Report (AAR/"Hot Wash").

---

## User Review Required

> [!IMPORTANT]
> **API Key Management** — The plan uses a `.env` file for the `GEMINI_API_KEY`. Please confirm this is acceptable, or if you prefer a different secrets mechanism.

> [!IMPORTANT]
> **Python Version** — The plan targets **Python 3.11+** and uses `pyproject.toml` with `pip install -e .` for local dev. Please confirm you have Python 3.11+ available.

> [!IMPORTANT]
> **Gemini Model** — The plan defaults to `gemini-2.0-flash`. Let me know if you'd prefer a different model (e.g., `gemini-2.5-pro`).

---

## Proposed Changes

### Project Layout

```
TTX-DIR-P.1/
├── _src/
│   └── ttx_dir/
│       ├── __init__.py
│       ├── models.py              # Pydantic data models
│       ├── state_manager.py       # Session JSON read/write
│       ├── prompt_templates.py    # Versioned prompt strings
│       ├── gemini_orchestrator.py  # Dual-pass Gemini API calls
│       ├── msel_loader.py         # MSEL scenario loader
│       ├── ttx_engine.py          # Main game-loop controller
│       ├── hotwash_generator.py   # AAR/Hot-Wash evaluator
│       ├── cli_interface.py       # CLI view (input/print only)
│       └── api_server.py          # FastAPI wrapper (Godot-ready)
├── data/
│   └── scenarios/
│       └── flood_scenario.json    # MSEL turns + infrastructure seeds
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_models.py
│   ├── test_state_manager.py
│   ├── test_gemini_orchestrator.py
│   ├── test_ttx_engine.py
│   └── test_hotwash_generator.py
├── pyproject.toml
├── GEMINI.md
└── .env.example
```

---

### 1. Environment & Scaffolding

#### [NEW] [pyproject.toml](file:///c:/00_Repos/Python/TTX-DIR-P.1/pyproject.toml)

- `[project]` section: name `ttx-dir`, Python ≥ 3.11, dependencies:
  - `google-genai` — official Google Generative AI SDK
  - `pydantic >= 2.0` — data validation & serialization
  - `python-dotenv` — `.env` loading for API key
  - `fastapi` + `uvicorn[standard]` — REST API layer
- `[project.optional-dependencies]` `dev`: `pytest`, `pytest-asyncio`, `httpx` (for TestClient)
- `[project.scripts]` entry-point: `ttx-dir = "ttx_dir.cli_interface:main"`

#### [NEW] [GEMINI.md](file:///c:/00_Repos/Python/TTX-DIR-P.1/GEMINI.md)

Project context file describing the repo purpose, tech stack, and key conventions.

#### [NEW] [.env.example](file:///c:/00_Repos/Python/TTX-DIR-P.1/.env.example)

Template with `GEMINI_API_KEY=your-key-here`.

---

### 2. Data Models (`models.py`)

#### [NEW] [models.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/models.py)

Pydantic v2 `BaseModel` classes mirroring the JSON schema from the design doc:

| Class | Key Fields | Purpose |
|---|---|---|
| `InfrastructureStatus` | `power`, `water_distribution`, `generators_fuel`, `stormwater_status`, `wells_status` | Tracks infrastructure state per turn |
| `TurnRecord` | `turn`, `inject_delivered`, `player_raw_input`, `extracted_ics_actions: list[str]` | One entry per completed turn |
| `SessionState` | `session_id`, `player_role`, `current_turn`, `scenario_context`, `infrastructure_status`, `turn_history: list[TurnRecord]` | Top-level session; serializable to/from JSON |
| `MSELInject` | `turn`, `inject_text`, `infrastructure_updates: dict` | Single MSEL entry |
| `AARReport` | `session_id`, `grades: dict[str, str]`, `summary`, `recommendations` | Hot Wash output |

All models use `model_dump()` / `model_validate()` for JSON round-tripping. Custom validators enforce that `current_turn` is between 1 and 4.

---

### 3. State Manager

#### [NEW] [state_manager.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/state_manager.py)

- `StateManager(session_dir: Path)` class
  - `create_session(session_id, player_role, scenario_context) → SessionState` — initializes JSON file
  - `load_session(session_id) → SessionState` — reads & validates JSON via Pydantic
  - `save_session(state: SessionState) → None` — atomic write (write to `.tmp`, then rename)
  - `append_turn(state, turn_record: TurnRecord) → SessionState` — appends to `turn_history`, increments `current_turn`
  - `update_infrastructure(state, updates: dict) → SessionState` — merges infrastructure deltas
- Uses `logging` module; raises custom `SessionNotFoundError` / `SessionCorruptedError`.

---

### 4. Prompt Templates

#### [NEW] [prompt_templates.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/prompt_templates.py)

Centralized, versioned prompt strings. Each is a Python function returning a formatted string:

- `extraction_prompt(player_input: str) → str` — Pass 1 system + user prompt asking Gemini to return a JSON list of ICS actions.
- `narrative_prompt(extracted_actions: list[str], inject_text: str, infrastructure: dict, turn_history: list) → str` — Pass 2 system + user prompt for the Exercise Director narrative.
- `hotwash_prompt(full_session: dict) → str` — Evaluator system prompt grading Command & Control, Resource Mgmt, and Public Information.

Keeping prompts in one file makes future iteration and A/B testing trivial.

---

### 5. Gemini Orchestrator (Service Layer)

#### [NEW] [gemini_orchestrator.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/gemini_orchestrator.py)

- `GeminiOrchestrator(api_key: str, model: str = "gemini-2.0-flash")` class
  - Uses `google.genai.Client` for API calls.
  - `extract_actions(player_input: str) → list[str]` — Pass 1. Sends extraction prompt, parses JSON response. Includes retry logic (up to 3 retries with exponential back-off) and JSON-repair fallback.
  - `generate_narrative(extracted_actions, inject_text, infrastructure, turn_history) → str` — Pass 2. Sends narrative prompt, returns generated text.
  - `generate_hotwash(session_state: dict) → AARReport` — Sends full session to evaluator prompt, parses structured response.
- All methods include `try/except` for API errors, logging, and timeout handling.
- **Design Pattern**: Strategy pattern — the orchestrator is injected into the engine, allowing easy mocking in tests.

---

### 6. MSEL Loader

#### [NEW] [msel_loader.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/msel_loader.py)

- `load_scenario(path: Path) → list[MSELInject]` — Loads and validates the scenario JSON.
- `get_inject(injects: list[MSELInject], turn: int) → MSELInject` — Returns the inject for the given turn.

#### [NEW] [flood_scenario.json](file:///c:/00_Repos/Python/TTX-DIR-P.1/data/scenarios/flood_scenario.json)

4-turn MSEL data directly from the design doc:

```json
{
  "scenario_id": "ttx_flood_001",
  "scenario_context": "Severe regional flooding, ICS structure active.",
  "default_infrastructure": { "power": "Online", "water_distribution": "Nominal", "generators_fuel": 100, "stormwater_status": "Normal", "wells_status": "Normal" },
  "turns": [
    { "turn": 1, "inject_text": "Flood watch issued...", "infrastructure_updates": {} },
    { "turn": 2, "inject_text": "9 inches of rain...", "infrastructure_updates": { "power": "Outage — multiple sectors", "generators_fuel": 60, "stormwater_status": "Releases occurring" } },
    { "turn": 3, "inject_text": "Cascading failures...", "infrastructure_updates": { "wells_status": "Flooded — contamination risk", "water_distribution": "Broken mains — reduced pressure" } },
    { "turn": 4, "inject_text": "Rain subsides...", "infrastructure_updates": { "generators_fuel": 30 } }
  ]
}
```

---

### 7. TTX Engine (Controller)

#### [NEW] [ttx_engine.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/ttx_engine.py)

- `TTXEngine(state_manager, orchestrator, msel_injects)` class
  - `start_session(session_id, player_role) → SessionState` — Creates session, delivers Turn 1 inject.
  - `process_turn(player_input: str) → tuple[str, SessionState]` — Core loop:
    1. Calls `orchestrator.extract_actions(player_input)`.
    2. Builds `TurnRecord`, calls `state_manager.append_turn()`.
    3. Fetches next inject from MSEL, calls `state_manager.update_infrastructure()`.
    4. Calls `orchestrator.generate_narrative()`.
    5. Returns `(narrative_text, updated_state)`.
  - `is_exercise_complete(state) → bool` — True when `current_turn > 4`.
  - `run_hotwash(state) → AARReport` — Delegates to `orchestrator.generate_hotwash()`, saves AAR to disk.
- **Design Pattern**: Mediator — the engine coordinates all other components without them knowing about each other.

---

### 8. CLI Interface (View)

#### [NEW] [cli_interface.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/cli_interface.py)

- `main()` — Entry-point function:
  1. Loads `.env`, instantiates `StateManager`, `GeminiOrchestrator`, loads MSEL.
  2. Creates `TTXEngine`.
  3. Displays welcome banner + scenario context.
  4. Loop: display inject → `input()` → `engine.process_turn()` → display narrative.
  5. On completion, runs hot wash → displays AAR summary → saves report file.
- **Strictly** no game logic; all decisions delegated to `TTXEngine`.

---

### 9. FastAPI Server (Godot-Ready)

#### [NEW] [api_server.py](file:///c:/00_Repos/Python/TTX-DIR-P.1/_src/ttx_dir/api_server.py)

- `POST /session` — Create a new session; returns initial inject.
- `POST /session/{session_id}/turn` — Submit player input; returns narrative + updated state.
- `GET /session/{session_id}/state` — Returns current session state.
- `POST /session/{session_id}/hotwash` — Triggers AAR generation; returns report.
- Run via `uvicorn ttx_dir.api_server:app --port 8000`.
- This is a thin wrapper — all logic is in `TTXEngine`.

---

## Verification Plan

### Automated Tests

All tests are in `tests/` and run with:

```powershell
cd c:\00_Repos\Python\TTX-DIR-P.1
pip install -e ".[dev]"
pytest tests/ -v
```

| Test File | What It Covers |
|---|---|
| `test_models.py` | Pydantic model creation, serialization round-trip, validation constraints (e.g., turn range) |
| `test_state_manager.py` | Create/load/save session, append turn, update infrastructure, error cases (missing file, corrupt JSON) |
| `test_gemini_orchestrator.py` | Mocked Gemini API responses; verifies extraction parsing, narrative generation, retry logic, error handling |
| `test_ttx_engine.py` | Full turn cycle with mocked orchestrator; verifies state transitions across all 4 turns and exercise completion |
| `test_hotwash_generator.py` | Mocked evaluator call; verifies AAR structure and file output |

### Manual Verification

> [!NOTE]
> Manual testing requires a valid `GEMINI_API_KEY` in `.env`.

1. **CLI Smoke Test** — Run `python -m ttx_dir.cli_interface` and play through all 4 turns. Verify:
   - Each turn displays an inject, accepts free-form text, and returns a narrative.
   - The AAR is generated and saved after Turn 4.
   - The `session_state.json` file is created and contains all 4 turn records.

2. **API Smoke Test** — Run `uvicorn ttx_dir.api_server:app --port 8000`, then use `curl` or the browser to:
   - `POST /session` → Confirm session creation + Turn 1 inject returned.
   - `POST /session/{id}/turn` with body `{"player_input": "..."}` → Confirm narrative returned.
   - `POST /session/{id}/hotwash` → Confirm AAR JSON returned.
