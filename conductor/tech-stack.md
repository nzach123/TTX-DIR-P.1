# Tech Stack

## Language & Core
- **Python 3.11+:** The primary programming language, chosen for its extensive libraries and ease of AI integration.
- **Pydantic v2:** Used for data validation and serialization of session states, infrastructure, and turn records.
- **Python-dotenv:** For managing the `GEMINI_API_KEY` and other environment variables.

## AI Layer
- **Google Generative AI SDK (`google-genai`):** Used to interact with Google's Gemini models (specifically `gemini-2.0-flash`).
- **Dual-Pass Orchestration:** 
    - Pass 1: Structured ICS action extraction.
    - Pass 2: Dynamic narrative generation.

## Communication & APIs
- **FastAPI:** A modern, high-performance web framework for building the project's API server.
- **Uvicorn:** An ASGI server for running the FastAPI application.

## Testing & Dev Tools
- **Pytest:** The framework for automated unit and integration testing.
- **Pytest-asyncio:** For testing asynchronous components (e.g., API calls).
- **Httpx:** For making requests during integration tests with FastAPI's `TestClient`.

## Data Storage
- **JSON-based Session Management:** Session state and turn history are stored as structured JSON files for simplicity and portability.
