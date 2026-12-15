"""A minimal, dependency-free UTF-8 byte tokenizer.

This tokenizer is intentionally simple and fully reproducible. Every UTF-8
byte maps to one token (0-255); EOS is token 256.
"""

from __future__ import annotations


class ByteTokenizer:
    """Encode UTF-8 text as byte IDs without external tokenizer libraries."""

    eos_token_id = 256
    vocab_size = 257

    def encode(self, text: str, *, add_eos: bool = False) -> list[int]:
        token_ids = list(text.encode("utf-8"))
        if add_eos:
            token_ids.append(self.eos_token_id)
        return token_ids

    def decode(self, token_ids: list[int]) -> str:
        data = bytes(token_id for token_id in token_ids if 0 <= token_id <= 255)
        return data.decode("utf-8", errors="replace")
