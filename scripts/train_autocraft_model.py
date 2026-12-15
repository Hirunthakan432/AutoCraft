"""Train the experimental AutoCraft language model from random initialization.

Example:
  python scripts/train_autocraft_model.py --input data/train.txt --steps 1000

The input corpus must be text that you own or are licensed to use.
"""

from __future__ import annotations

import argparse
import random
from pathlib import Path

import torch
import torch.nn.functional as F

from src.llm.autocraft_model import AutoCraftConfig, AutoCraftGPT, ByteTokenizer


def get_batch(
    tokens: torch.Tensor,
    *,
    batch_size: int,
    block_size: int,
    device: torch.device,
) -> tuple[torch.Tensor, torch.Tensor]:
    if tokens.numel() <= block_size + 1:
        raise ValueError(
            f"Training corpus needs more than {block_size + 1} tokens; "
            f"found {tokens.numel()}."
        )
    starts = torch.randint(tokens.numel() - block_size - 1, (batch_size,))
    x = torch.stack([tokens[i : i + block_size] for i in starts])
    y = torch.stack([tokens[i + 1 : i + block_size + 1] for i in starts])
    return x.to(device), y.to(device)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="UTF-8 training text file")
    parser.add_argument("--out", type=Path, default=Path("checkpoints/autocraft-0.1.pt"))
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    parser.add_argument("--save-every", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.steps < 1 or args.batch_size < 1 or args.save_every < 1:
        parser.error("--steps, --batch-size and --save-every must be positive")

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    text = args.input.read_text(encoding="utf-8")
    tokenizer = ByteTokenizer()
    encoded = tokenizer.encode(text, add_eos=True)
    tokens = torch.tensor(encoded, dtype=torch.long)
    split = max(1, int(len(tokens) * 0.9))
    train_tokens = tokens[:split]
    validation_tokens = tokens[split:]
    if train_tokens.numel() <= args.block_size + 1:
        parser.error("Training text is too short for this block size; add more text or reduce it.")

    config = AutoCraftConfig(block_size=args.block_size)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AutoCraftGPT(config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    print(f"Device: {device}")
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"Training tokens: {train_tokens.numel():,}")
    print("Training from randomly initialized weights.")

    for step in range(1, args.steps + 1):
        model.train()
        x, y = get_batch(
            train_tokens,
            batch_size=args.batch_size,
            block_size=config.block_size,
            device=device,
        )
        logits = model(x)
        loss = F.cross_entropy(logits.reshape(-1, config.vocab_size), y.reshape(-1))
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if step == 1 or step % 25 == 0:
            print(f"step {step:5d}/{args.steps} | train loss {loss.item():.4f}")

        if step % args.save_every == 0 or step == args.steps:
            checkpoint = {
                "model_state_dict": model.state_dict(),
                "config": config.to_dict(),
                "step": step,
                "training_loss": float(loss.item()),
                "tokenizer": "utf8-byte-v1",
            }
            torch.save(checkpoint, args.out)
            print(f"Saved checkpoint: {args.out}")

    print("Training run complete. This prototype needs substantial data and evaluation.")


if __name__ == "__main__":
    main()
