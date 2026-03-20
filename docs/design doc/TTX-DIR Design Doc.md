
### ## 1. System Architecture Overview

The system will utilize a **Model-View-Controller (MVC)** pattern. This decoupling is what will allow you to rip out the Command Line Interface (CLI) later and plug the Python backend directly into a visual engine.

- **View (`cli_interface.py`):** Strictly handles `input()` and `print()`. It contains zero game logic.

- **Controller (`ttx_engine.py`):** The main loop. It routes user input to the AI, updates the state, and triggers the next inject.

- **Model (`state_manager.py`):** The source of truth. It reads and writes to a local JSON file to maintain the session state.

- **Service Layer (`gemini_orchestrator.py`):** The only module that interacts with the Google Gemini API.

---

### ## 2. Data Schema & Session Persistence

To maintain continuity across a massive context window, we won't feed Gemini the entire raw chat log every turn. Instead, we will maintain a `session_state.json` file. This acts as the memory bank.

JSON

```
{
  "session_id": "ttx_flood_001",
  "player_role": "Incident Commander",
  "current_turn": 1,
  "scenario_context": "Severe regional flooding, ICS structure active.",
  "infrastructure_status": {
    "power": "Online",
    "water_distribution": "Nominal",
    "generators_fuel": 100
  },
  "turn_history": [
    {
      "turn": 1,
      "inject_delivered": "Flood watch issued, 12 inches of rain expected.",
      "player_raw_input": "I am establishing command at the EOC and requesting sandbags from public works.",
      "extracted_ics_actions": ["Established Command", "Resource Request: Sandbags"]
    }
  ]
}
```

_Engineering Note:_ By feeding Gemini only the `turn_history` and `infrastructure_status`, we drastically reduce token consumption and latency while keeping the AI perfectly grounded in the current reality.

---

### ## 3. Dynamic Prompt Orchestration (Gemini API Layer)

Handling free-form paragraph input from DEM practitioners requires a **Dual-Pass AI Architecture**. We cannot trust a single prompt to both evaluate ICS mechanics and write a compelling story.

**Pass 1: The Extraction Pass (Structured Output)**

When the player submits their free-form paragraph, `gemini_orchestrator.py` sends a hidden prompt.

- **Prompt Goal:** "Analyze the following player input. Extract concrete ICS actions (e.g., resource deployments, delegation, communication). Return ONLY a JSON list of actions."

- **Result:** The `state_manager.py` updates the JSON schema with these hard facts.

**Pass 2: The Narrative Pass (Text Generation)**

The controller pulls the next inject from the MSEL and feeds it to Gemini alongside the extracted actions.

- **Prompt Goal:** "You are the Exercise Director. The player took [Extracted Actions]. The next inject is [Inject X]. Write a realistic, in-universe response detailing the consequences of their actions and delivering the new inject."

- **Result:** The player receives a highly personalized, dynamic narrative consequence.

---

### ## 4. State Manager & The MSEL Master Loop

The `ttx_engine.py` will rigidly enforce the timeline based on the North Carolina framework, adapting it to our localized scenario:

- **Turn 1:** The system pushes the notification of a flood watch and the expectation of receiving an additional 12 inches of rain.

- **Turn 2:** The state updates to reflect 9 inches of rain, power outages, generator fuel depletion, and storm water/wastewater releases. The AI evaluates how well the player's Turn 1 staging prepared them for this.

- **Turn 3:** The state introduces cascading failures: private drinking water wells are flooded, and the main distribution system is impacted by broken mains.

- **Turn 4:** The rain subsides, and the state introduces public pressure: residents demand to know when the systems will be operational and if their wells are safe.

---

### ## 5. The "Hot Wash" Evaluation Module

Once Turn 4 is resolved, the `ttx_engine.py` triggers the `hotwash_generator()`.

This function gathers the complete `session_state.json` and makes a final, high-token API call to Gemini using a strict Evaluator System Prompt. It asks Gemini to grade the transcript against core ICS pillars:

1. **Command and Control:** Was the ICS structure maintained?

2. **Resource Management:** Were mutual aid and fuel supplies prioritized ahead of the Turn 2 failures?

3. **Public Information:** Were the media and public addressed proactively regarding the water contamination in Turn 4?

The output is formatted as a formal After Action Report (AAR) and saved as a `.txt` or `.md` file for the player to review.

---

### ## 6. Roadmap: Godot Transition Strategy

To ensure this Python script isn't thrown away when you want a graphical interface, we will build it as a local server.

When you are ready to move to Godot:

1. Wrap the `ttx_engine.py` functions in a lightweight **FastAPI** or **Flask** wrapper.

2. Instead of `input()`, the Python script will listen for `POST` requests on `localhost:8000`.

3. In Godot, you will use the `HTTPRequest` node to send the player's text box input to the Python server.

4. The Python server runs the dual-pass Gemini logic and returns the narrative and the updated state as JSON.

5. Godot parses that JSON to update the screen text, change weather particle effects, or update the status of infrastructure icons on a UI map.

---
