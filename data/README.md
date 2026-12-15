# AutoCraft starter datasets

This folder contains project-authored educational text for validating and
improving the from-scratch AutoCraft training pipeline. These small corpora are
experiments, not production training data and do not establish coding ability.

## Files

- `autocraft_seed.txt`: original v0.1 Python seed corpus.
- `python_fundamentals_v02.txt`: additional original Python explanations and examples.
- `autocraft_training_v02.txt`: concatenation of the two authored corpora; use this
  file for the v0.2 training experiment.
- `manifest.json`: provenance, format, and limitations.

## Train with a held-out validation split

From the repository root:

```bash
python scripts/train_autocraft_model.py \
  --input data/autocraft_training_v02.txt \
  --out checkpoints/autocraft-0.2.pt \
  --steps 500 \
  --batch-size 8 \
  --block-size 64 \
  --eval-every 50 \
  --eval-batches 10 \
  --save-every 100
```

The trainer reserves the final 10% of the token stream for validation by
default. Training and validation losses are estimated on fresh batches and
reported separately. This is a simple sequential holdout, not a rigorous
benchmark; adjacent text can be related, so interpret the result cautiously.

Only use material you wrote, public-domain material, or material whose licence
permits the intended use. Record provenance and licence details for each source,
remove duplicates, and review examples. Do not add private information,
credentials, secrets, or personal data.

Generated model output is untrusted. Do not execute generated code.
