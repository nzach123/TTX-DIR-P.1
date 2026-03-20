# TTX-DIR-P.1 Project Context

## Overview
AI-driven tabletop exercise (TTX) simulator for emergency management training.

## Tech Stack
- **Language:** Python 3.11+
- **AI SDK:** `google-genai` (Google Gemini API)
- **Data Models:** `pydantic >= 2.0`
- **API Framework:** `FastAPI`
- **Testing:** `pytest`, `pytest-asyncio`

## Key Conventions
- **Dual-Pass AI:** Pass 1 extracts ICS actions (JSON); Pass 2 generates narrative consequences.
- **TDD:** Write tests before implementation.
- **State Management:** JSON-based persistence in `data/sessions/`.
- **Async:** Use async/await for API and IO operations where appropriate.
