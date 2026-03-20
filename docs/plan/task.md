# TTX-DIR-P.1 — Task Checklist

## Phase 0 — Planning
- [/] Analyze design document and project structure
- [/] Write implementation plan (`implementation_plan.md`)
- [ ] Get user approval on the plan

## Phase 1 — Environment & Scaffolding
- [ ] Create `GEMINI.md` project context file
- [ ] Create `pyproject.toml` with dependencies (google-genai, pydantic, fastapi, uvicorn, pytest, etc.)
- [ ] Create package layout under `_src/ttx_dir/`
- [ ] Create `__init__.py` files for all packages

## Phase 2 — Data Models & Schemas
- [ ] Implement `models.py` — Pydantic models for session state, turn history, infrastructure, AAR
- [ ] Create default `session_state.json` template
- [ ] Implement `state_manager.py` — CRUD operations on the session JSON

## Phase 3 — Gemini Orchestrator (Service Layer)
- [ ] Implement `gemini_orchestrator.py` — Extraction Pass (structured JSON output)
- [ ] Implement `gemini_orchestrator.py` — Narrative Pass (text generation)
- [ ] Implement `prompt_templates.py` — Versioned prompt templates

## Phase 4 — MSEL & Engine
- [ ] Define MSEL data file (`msel_flood_scenario.json`)
- [ ] Implement `ttx_engine.py` — Main game loop, turn progression, state wiring
- [ ] Implement `hotwash_generator.py` — AAR generation via Gemini evaluator prompt

## Phase 5 — CLI View
- [ ] Implement `cli_interface.py` — Input/output display, zero game logic

## Phase 6 — API Layer (Godot-Ready)
- [ ] Implement `api_server.py` — FastAPI wrapper around `ttx_engine.py`

## Phase 7 — Testing & Verification
- [ ] Unit tests for `models.py` and `state_manager.py`
- [ ] Unit tests for `gemini_orchestrator.py` (mocked API)
- [ ] Integration test for full turn cycle
- [ ] Manual smoke test of CLI flow

## Phase 8 — Documentation & Walkthrough
- [ ] Inline docstrings for all public APIs
- [ ] Create walkthrough artifact
