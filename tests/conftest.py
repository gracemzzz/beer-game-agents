import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from beergame.config import load_config  # noqa: E402


@pytest.fixture
def small_config(tmp_path):
    """A 6-week, 2-block, 2-condition experiment in a temporary folder."""
    config = {
        "title": "test",
        "weeks": 6,
        "demand": {"type": "uniform", "low": 0, "high": 8},
        "blocks": {"count": 2, "first_seed": 99},
        "conditions": {
            "A": {"label": "120 s", "fictional_seconds": 120, "reading": "prompts/reading_control.md"},
            "B": {"label": "8 s", "fictional_seconds": 8, "reading": "prompts/reading_control.md"},
        },
        "prompts": {"instructions": "prompts/student.md", "time_allowance": "prompts/time_allowance.md",
                    "quiz": "prompts/quiz.json"},
        "memory": "full_conversation",
        "agent": {"provider": "openai", "model": "test-model", "max_output_tokens": 1000,
                  "price_usd_per_million_tokens": {"input": 1.0, "cached_input": 0.1, "output": 10.0}},
        "budget_usd": 1.0,
        "analysis": {"fit_weeks": 6, "comparisons": [["B", "A"]]},
    }
    (tmp_path / "config.json").write_text(json.dumps(config))
    return load_config(tmp_path)
