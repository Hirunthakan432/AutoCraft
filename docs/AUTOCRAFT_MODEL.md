# AutoCraft Native Model — 0.1 Prototype

AutoCraft's native model is an experimental decoder-only Transformer initialized
with random weights. It does not call OpenAI, Gemini, Claude, Ollama, or another
model provider.

## Current prototype

- UTF-8 byte tokenizer: token IDs 0–255 represent bytes; ID 256 is EOS.
- GPT-style causal Transformer implemented in PyTorch.
- Next-token prediction training objective.
- Checkpoints contain model weights, model configuration, step, and loss.
- Training is an offline development task; it is not part of the Vercel API runtime.

This first configuration is deliberately small (approximately one million
parameters). It validates the architecture and training pipeline; it is not yet
a capable coding assistant and must not be presented as one.

## Setup

Install the optional training dependency in a Python environment:

```bash
python -m pip install -r requirements-model.txt
```

Prepare a UTF-8 text corpus at `data/train.txt`. Use only material you wrote,
material in the public domain, or material whose licence explicitly permits
this use. Keep source URLs, licence details, and attribution in a separate
dataset manifest. Do not put private data, secrets, API keys, or personal
information into the corpus.

## Run a small smoke-training session

```bash
python scripts/train_autocraft_model.py --input data/train.txt --steps 100 --batch-size 4 --block-size 64
```

The script automatically selects CUDA when a compatible GPU is available;
otherwise it uses the CPU. It saves resumable model weights at the end of the
run and at each configured checkpoint interval.

## Next development stages

1. Add automated tokenizer and model tests.
2. Add validation loss, checkpoint resume, and deterministic evaluation.
3. Create a documented, licensed programming dataset with deduplication.
4. Train on free GPU sessions where available and save checkpoints frequently.
5. Add generation tests and only then implement the AutoCraft provider adapter.
6. Host inference separately from Vercel and preserve the existing execution
   isolation and authentication boundaries.
