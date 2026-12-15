"""Tests for AutoCraft checkpoint inference and text generation."""

import pytest

torch = pytest.importorskip("torch")

from src.llm.autocraft_model import AutoCraftConfig, AutoCraftGPT
from scripts.generate_autocraft_model import generate_tokens


def test_generation_returns_prompt_and_respects_token_limit() -> None:
    config = AutoCraftConfig(block_size=8, d_model=32, n_heads=4, n_layers=1, dropout=0.0)
    model = AutoCraftGPT(config)
    prompt = [65, 66]
    result = generate_tokens(
        model,
        prompt,
        max_new_tokens=3,
        temperature=1.0,
        top_k=5,
        device=torch.device("cpu"),
    )
    assert result[: len(prompt)] == prompt
    assert len(result) <= len(prompt) + 3


def test_generation_rejects_empty_prompt() -> None:
    config = AutoCraftConfig(block_size=8, d_model=32, n_heads=4, n_layers=1)
    model = AutoCraftGPT(config)
    with pytest.raises(ValueError, match="Prompt"):
        generate_tokens(
            model,
            [],
            max_new_tokens=1,
            device=torch.device("cpu"),
        )
