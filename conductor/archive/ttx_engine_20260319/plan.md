# Implementation Plan: Build core TTX engine and Gemini-driven dual-pass simulation

## Phase 1: Environment & Data Models [checkpoint: ca6a761]
- [x] Task: Project Scaffolding
    - [ ] Create `pyproject.toml` with dependencies.
    - [ ] Set up `_src/ttx_dir/` package structure.
    - [ ] Create `.env.example` and `GEMINI.md`.
- [x] Task: Implement Data Models (`models.py`)
    - [ ] Write tests for `InfrastructureStatus` and `TurnRecord`.
    - [ ] Implement `InfrastructureStatus` and `TurnRecord` models.
    - [ ] Write tests for `SessionState` and `MSELInject`.
    - [ ] Implement `SessionState` and `MSELInject` models.
- [x] Task: Implement State Manager (`state_manager.py`)
    - [ ] Write tests for session creation and saving.
    - [ ] Implement `StateManager` with atomic write operations.
    - [ ] Write tests for session loading and turn appending.
    - [ ] Implement loading and history management.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Environment & Data Models' (Protocol in workflow.md)

## Phase 2: AI Orchestration & Scenarios [checkpoint: ad1ab49]
- [x] Task: Implement Prompt Templates (`prompt_templates.py`)
    - [ ] Define versioned extraction and narrative prompts.
- [x] Task: Implement Gemini Orchestrator (`gemini_orchestrator.py`)
    - [ ] Write tests for action extraction (mocked API).
    - [ ] Implement `extract_actions` with retry logic.
    - [ ] Write tests for narrative generation (mocked API).
    - [ ] Implement `generate_narrative`.
- [x] Task: Implement MSEL Loader (`msel_loader.py`)
    - [ ] Define `flood_scenario.json` data.
    - [ ] Write tests for scenario loading.
    - [ ] Implement `load_scenario` and `get_inject`.
- [x] Task: Conductor - User Manual Verification 'Phase 2: AI Orchestration & Scenarios' (Protocol in workflow.md)

## Phase 3: Engine & CLI [checkpoint: 9e55f32]
- [x] Task: Implement TTX Engine (`ttx_engine.py`)
    - [ ] Write tests for turn processing and state transitions.
    - [ ] Implement `TTXEngine` core logic.
    - [ ] Write tests for exercise completion and Hot Wash triggering.
- [x] Task: Implement CLI Interface (`cli_interface.py`)
    - [ ] Create main entry point with dependency injection.
    - [ ] Implement basic input/output loop.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Engine & CLI' (Protocol in workflow.md)
