"""Small decoder-only Transformer language model implemented in PyTorch."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import torch
from torch import nn


@dataclass
class AutoCraftConfig:
    vocab_size: int = 257
    block_size: int = 128
    d_model: int = 128
    n_heads: int = 4
    n_layers: int = 4
    dropout: float = 0.1

    def __post_init__(self) -> None:
        if self.d_model % self.n_heads:
            raise ValueError("d_model must be divisible by n_heads")
        if min(self.vocab_size, self.block_size, self.d_model, self.n_heads, self.n_layers) <= 0:
            raise ValueError("Model dimensions must be positive")

    def to_dict(self) -> dict:
        return asdict(self)


class CausalSelfAttentionBlock(nn.Module):
    """Transformer encoder block with a causal attention mask."""

    def __init__(self, config: AutoCraftConfig) -> None:
        super().__init__()
        self.norm = nn.LayerNorm(config.d_model)
        self.attention = nn.MultiheadAttention(
            config.d_model,
            config.n_heads,
            dropout=config.dropout,
            batch_first=True,
        )
        self.dropout = nn.Dropout(config.dropout)
        self.ffn = nn.Sequential(
            nn.LayerNorm(config.d_model),
            nn.Linear(config.d_model, 4 * config.d_model),
            nn.GELU(),
            nn.Linear(4 * config.d_model, config.d_model),
            nn.Dropout(config.dropout),
        )

    def forward(self, x: torch.Tensor, causal_mask: torch.Tensor) -> torch.Tensor:
        normalized = self.norm(x)
        attended, _ = self.attention(
            normalized,
            normalized,
            normalized,
            attn_mask=causal_mask,
            need_weights=False,
        )
        x = x + self.dropout(attended)
        return x + self.ffn(x)


class AutoCraftGPT(nn.Module):
    """A compact GPT-style model trained with next-token prediction."""

    def __init__(self, config: AutoCraftConfig | None = None) -> None:
        super().__init__()
        self.config = config or AutoCraftConfig()
        self.token_embedding = nn.Embedding(self.config.vocab_size, self.config.d_model)
        self.position_embedding = nn.Embedding(self.config.block_size, self.config.d_model)
        self.blocks = nn.ModuleList(
            CausalSelfAttentionBlock(self.config) for _ in range(self.config.n_layers)
        )
        self.final_norm = nn.LayerNorm(self.config.d_model)
        self.language_head = nn.Linear(self.config.d_model, self.config.vocab_size, bias=False)
        self.language_head.weight = self.token_embedding.weight

    def forward(self, token_ids: torch.Tensor) -> torch.Tensor:
        if token_ids.ndim != 2:
            raise ValueError("token_ids must have shape [batch, sequence]")
        _, sequence_length = token_ids.shape
        if sequence_length > self.config.block_size:
            raise ValueError("Input sequence exceeds configured block_size")

        positions = torch.arange(sequence_length, device=token_ids.device)
        x = self.token_embedding(token_ids) + self.position_embedding(positions)
        causal_mask = torch.triu(
            torch.ones(sequence_length, sequence_length, device=token_ids.device, dtype=torch.bool),
            diagonal=1,
        )
        for block in self.blocks:
            x = block(x, causal_mask)
        return self.language_head(self.final_norm(x))
