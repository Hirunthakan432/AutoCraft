# AutoCraft starter dataset

This folder contains a tiny, project-authored seed corpus for validating the
from-scratch training pipeline. It is not a production training dataset and
does not establish meaningful coding ability.

## Files

- `autocraft_seed.txt`: original Python explanations and examples written for
  this project.
- `manifest.json`: provenance, format, and limitations.

## Use

Run:

```bash
python scripts/train_autocraft_model.py --input data/autocraft_seed.txt --steps 100 --batch-size 4 --block-size 64
```

The corpus is intentionally small. Use it only for a pipeline smoke test. For
serious training, expand the corpus with carefully reviewed, original or
appropriately licensed material, record provenance and licence terms for every
source, remove duplicates, and create separate train/validation splits.

Do not add private information, credentials, secrets, or material whose licence
does not permit the intended use.
