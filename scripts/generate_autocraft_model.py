"""Run text generation with an AutoCraft native-model checkpoint.

Example:
  python scripts/generate_autocraft_model.py --checkpoint checkpoints/autocraft-0.1.pt --prompt "def add(a, b):" --max-new-tokens 80
"""

from __future__ import annotations

import argparse
from pathlib import Path

import torch

from src.llm.autocraft_model import AutoCraftConfig, AutoCraftGPT, ByteTokenizer


def generate_tokens(
    model: AutoCraftGPT,
    prompt_ids: list[int],
    *,
    max_new_tokens: int,
    temperature: float = 1.0,
    top_k: int | None = None,
    device: torch.device,
) -> list[int]:
    """Generate token IDs autoregressively, bounded by the model context."""
    if not prompt_ids:
        raise ValueError("Prompt must encode to at least one token")
    if max_new_tokens < 0:
        raise ValueError("max_new_tokens must be non-negative")
    if temperature <= 0:
        raise ValueError("temperature must be greater than zero")
    if top_k is not None and top_k < 1:
        raise ValueError("top_k must be at least 1")

    generated = list(prompt_ids)
    model.eval()

    with torch.inference_mode():
        for _ in range(max_new_tokens):
            context = generated[-model.config.block_size :]
            input_ids = torch.tensor([context], dtype=torch.long, device=device)
            logits = model(input_ids)[:, -1, :] / temperature

            if top_k is not None:
                count = min(top_k, logits.size(-1))
                cutoff = torch.topk(logits, count, dim=-1).values[:, -1, None]
                logits = logits.masked_fill(logits < cutoff, float("-inf"))

            probabilities = torch.softmax(logits, dim=-1)
            next_token = int(torch.multinomial(probabilities, num_samples=1).item())
            if next_token == ByteTokenizer.eos_token_id:
                break
            generated.append(next_token)

    return generated


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, default=Path("checkpoints/autocraft-0.1.pt"))
    parser.add_argument("--prompt", required=True, help="Text prompt to continue")
    parser.add_argument("--max-new-tokens", type=int, default=100)
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--top-k", type=int, default=40)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()

    if args.max_new_tokens < 0:
        parser.error("--max-new-tokens must be non-negative")
    if args.temperature <= 0:
        parser.error("--temperature must be greater than zero")
    if args.top_k < 1:
        parser.error("--top-k must be at least 1")

    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA was requested but is not available")
    device = torch.device(
        "cuda" if args.device == "cuda" or (args.device == "auto" and torch.cuda.is_available()) else "cpu"
    )

    if not args.checkpoint.is_file():
        parser.error(f"Checkpoint not found: {args.checkpoint}")

    checkpoint = torch.load(args.checkpoint, map_location=device, weights_only=True)
    config = AutoCraftConfig(**checkpoint["config"])
    model = AutoCraftGPT(config).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    tokenizer = ByteTokenizer()
    prompt_ids = tokenizer.encode(args.prompt)
    generated_ids = generate_tokens(
        model,
        prompt_ids,
        max_new_tokens=args.max_new_tokens,
        temperature=args.temperature,
        top_k=args.top_k,
        device=device,
    )

    print(f"Device: {device}")
    print(f"Checkpoint step: {checkpoint.get('step', 'unknown')}")
    print("\n--- Generated text ---")
    print(tokenizer.decode(generated_ids))
    print("--- End ---")


if __name__ == "__main__":
    main()
