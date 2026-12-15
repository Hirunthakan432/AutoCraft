"""Train AutoCraft from a UTF-8 corpus with a held-out validation split."""

from __future__ import annotations

import argparse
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
    """Sample next-token training pairs from a one-dimensional token stream."""
    if tokens.numel() <= block_size + 1:
        raise ValueError(
            f"Corpus split needs more than {block_size + 1} tokens; found {tokens.numel()}."
        )
    starts = torch.randint(tokens.numel() - block_size - 1, (batch_size,))
    x = torch.stack([tokens[i : i + block_size] for i in starts])
    y = torch.stack([tokens[i + 1 : i + block_size + 1] for i in starts])
    return x.to(device), y.to(device)


@torch.inference_mode()
def estimate_loss(
    model: AutoCraftGPT,
    train_tokens: torch.Tensor,
    validation_tokens: torch.Tensor,
    *,
    batch_size: int,
    block_size: int,
    eval_batches: int,
    device: torch.device,
) -> tuple[float, float]:
    """Estimate mean train and validation loss on fresh random batches."""
    model.eval()
    results: list[float] = []
    for split in (train_tokens, validation_tokens):
        losses = []
        for _ in range(eval_batches):
            x, y = get_batch(
                split, batch_size=batch_size, block_size=block_size, device=device
            )
            logits = model(x)
            loss = F.cross_entropy(logits.reshape(-1, model.config.vocab_size), y.reshape(-1))
            losses.append(float(loss.item()))
        results.append(sum(losses) / len(losses))
    return results[0], results[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="UTF-8 training corpus")
    parser.add_argument("--out", type=Path, default=Path("checkpoints/autocraft-0.2.pt"))
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    parser.add_argument("--save-every", type=int, default=100)
    parser.add_argument("--eval-every", type=int, default=100)
    parser.add_argument("--eval-batches", type=int, default=10)
    parser.add_argument("--validation-fraction", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if min(args.steps, args.batch_size, args.save_every, args.eval_every, args.eval_batches) < 1:
        parser.error("steps, batch-size, save-every, eval-every and eval-batches must be positive")
    if not 0.05 <= args.validation_fraction <= 0.5:
        parser.error("--validation-fraction must be between 0.05 and 0.5")

    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    text = args.input.read_text(encoding="utf-8")
    if not text.strip():
        parser.error("Training corpus is empty")
    encoded = ByteTokenizer().encode(text, add_eos=True)
    tokens = torch.tensor(encoded, dtype=torch.long)
    split_at = int(len(tokens) * (1.0 - args.validation_fraction))
    train_tokens, validation_tokens = tokens[:split_at], tokens[split_at:]
    for name, split in (("training", train_tokens), ("validation", validation_tokens)):
        if split.numel() <= args.block_size + 1:
            parser.error(
                f"{name.capitalize()} split has {split.numel()} tokens; "
                f"need more than {args.block_size + 1}. Add data or reduce block size."
            )

    config = AutoCraftConfig(block_size=args.block_size)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AutoCraftGPT(config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    print(f"Device: {device}")
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"Total tokens: {tokens.numel():,}")
    print(f"Training tokens: {train_tokens.numel():,}")
    print(f"Validation tokens: {validation_tokens.numel():,}")
    print("Training from randomly initialized weights.")

    last_validation_loss: float | None = None
    for step in range(1, args.steps + 1):
        model.train()
        x, y = get_batch(
            train_tokens, batch_size=args.batch_size,
            block_size=config.block_size, device=device,
        )
        logits = model(x)
        loss = F.cross_entropy(logits.reshape(-1, config.vocab_size), y.reshape(-1))
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        should_evaluate = step % args.eval_every == 0 or step == args.steps
        if step == 1 or step % 25 == 0:
            print(f"step {step:5d}/{args.steps} | batch train loss {loss.item():.4f}")

        if should_evaluate:
            train_loss, last_validation_loss = estimate_loss(
                model, train_tokens, validation_tokens,
                batch_size=args.batch_size, block_size=config.block_size,
                eval_batches=args.eval_batches, device=device,
            )
            print(
                f"evaluation step {step:5d} | "
                f"train loss {train_loss:.4f} | validation loss {last_validation_loss:.4f}"
            )

        if step % args.save_every == 0 or step == args.steps:
            checkpoint = {
                "model_state_dict": model.state_dict(),
                "config": config.to_dict(),
                "step": step,
                "training_loss": float(loss.item()),
                "validation_loss": last_validation_loss,
                "tokenizer": "utf8-byte-v1",
                "dataset": str(args.input),
                "seed": args.seed,
            }
            torch.save(checkpoint, args.out)
            print(f"Saved checkpoint: {args.out}")

    print("Training complete. Compare training and validation loss; this prototype is not yet a capable coding assistant.")


if __name__ == "__main__":
    main()
