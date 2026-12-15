"""Tests for held-out validation in AutoCraft training."""

import pytest

torch = pytest.importorskip("torch")

from scripts.train_autocraft_model import estimate_loss
from src.llm.autocraft_model import AutoCraftConfig, AutoCraftGPT


def test_estimate_loss_returns_finite_train_and_validation_values() -> None:
    config = AutoCraftConfig(block_size=8, d_model=32, n_heads=4, n_layers=1, dropout=0.0)
    model = AutoCraftGPT(config)
    train_tokens = torch.randint(0, config.vocab_size, (80,))
    validation_tokens = torch.randint(0, config.vocab_size, (40,))

    train_loss, validation_loss = estimate_loss(
        model,
        train_tokens,
        validation_tokens,
        batch_size=2,
        block_size=config.block_size,
        eval_batches=2,
        device=torch.device("cpu"),
    )

    assert train_loss > 0
    assert validation_loss > 0
    assert torch.isfinite(torch.tensor(train_loss))
    assert torch.isfinite(torch.tensor(validation_loss))
