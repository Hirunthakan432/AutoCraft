"""Tests for the optional AutoCraft native-model package."""

import pytest

torch = pytest.importorskip("torch")

from src.llm.autocraft_model import AutoCraftConfig, AutoCraftGPT, ByteTokenizer


def test_byte_tokenizer_round_trip() -> None:
    tokenizer = ByteTokenizer()
    text = "AutoCraft: தமிழ் + Python"
    assert tokenizer.decode(tokenizer.encode(text)) == text


def test_byte_tokenizer_eos() -> None:
    tokenizer = ByteTokenizer()
    assert tokenizer.encode("Hi", add_eos=True) == [72, 105, tokenizer.eos_token_id]


def test_model_output_shape() -> None:
    config = AutoCraftConfig(block_size=16, d_model=32, n_heads=4, n_layers=2)
    model = AutoCraftGPT(config)
    tokens = torch.randint(0, config.vocab_size, (2, 12))
    assert model(tokens).shape == (2, 12, config.vocab_size)


def test_model_rejects_sequence_longer_than_context() -> None:
    config = AutoCraftConfig(block_size=8, d_model=32, n_heads=4, n_layers=1)
    model = AutoCraftGPT(config)
    tokens = torch.randint(0, config.vocab_size, (1, 9))
    with pytest.raises(ValueError, match="block_size"):
        model(tokens)


def test_causal_attention_does_not_see_future_tokens() -> None:
    torch.manual_seed(7)
    config = AutoCraftConfig(
        block_size=8, d_model=32, n_heads=4, n_layers=2, dropout=0.0
    )
    model = AutoCraftGPT(config).eval()
    first = torch.tensor([[1, 2, 3, 4]])
    changed_future = torch.tensor([[1, 2, 9, 8]])
    with torch.no_grad():
        first_logits = model(first)
        changed_logits = model(changed_future)
    torch.testing.assert_close(first_logits[:, :2], changed_logits[:, :2])
