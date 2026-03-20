from ttx_dir.prompt_templates import extraction_prompt, narrative_prompt

def test_extraction_prompt():
    prompt = extraction_prompt("Activate EOC and call for backup.")
    assert "Activate EOC" in prompt
    assert "JSON" in prompt

def test_narrative_prompt():
    prompt = narrative_prompt(
        ["Notify Team", "Deploy Sandbags"],
        "Rising flood waters.",
        {"power": "Online"},
        [{"turn": 1, "player_raw_input": "First action"}]
    )
    assert "Rising flood waters" in prompt
    assert "Deploy Sandbags" in prompt
    assert "power: Online" in prompt
    assert "Turn 1" in prompt
