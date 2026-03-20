import json
import logging
import time
from typing import Any
from google import genai
from ttx_dir.prompt_templates import extraction_prompt, narrative_prompt, hotwash_prompt

logger = logging.getLogger(__name__)

class GeminiOrchestrator:
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required and cannot be empty")
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def _generate(self, prompt: str, max_retries: int = 3) -> str:
        """Send a prompt to Gemini with retry logic and exponential backoff."""
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                if not response.text:
                    raise ValueError("Empty response from Gemini")
                return response.text
            except Exception as e:
                logger.warning(f"Gemini API attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    raise
                time.sleep(2 ** attempt)  # Exponential back-off
        raise RuntimeError("Unreachable: retry loop exited without return or raise")

    def extract_actions(self, player_input: str) -> list[str]:
        prompt = extraction_prompt(player_input)
        response_text = self._generate(prompt)
        
        # Clean response if it contains markdown code blocks
        clean_text = response_text.strip()
        if clean_text.startswith("```"):
            clean_text = clean_text.split("```")[1]
            if clean_text.startswith("json"):
                clean_text = clean_text[4:]
            clean_text = clean_text.strip()

        try:
            actions = json.loads(clean_text)
            if not isinstance(actions, list):
                raise ValueError("Expected a JSON list")
            return actions
        except json.JSONDecodeError:
            # Simple retry/repair logic could go here
            logger.error(f"Failed to parse extraction JSON: {clean_text}")
            # If parsing fails, try one more time or return empty
            return self._generate_repair_json(player_input)

    def _generate_repair_json(self, player_input: str) -> list[str]:
        """Fallback: re-request valid JSON from Gemini if initial parse failed."""
        repair_prompt = f"Return ONLY a valid JSON list of strings for these actions: {player_input}"
        try:
            text = self._generate(repair_prompt, max_retries=1)
            return json.loads(text.strip())
        except Exception as e:
            logger.error(f"JSON repair failed for input: {e}")
            return []

    def generate_narrative(
        self, 
        extracted_actions: list[str], 
        inject_text: str, 
        infrastructure: dict[str, Any], 
        turn_history: list[dict]
    ) -> str:
        prompt = narrative_prompt(extracted_actions, inject_text, infrastructure, turn_history)
        return self._generate(prompt)

    def generate_hotwash(self, session_state_dict: dict) -> str:
        prompt = hotwash_prompt(session_state_dict)
        return self._generate(prompt)
