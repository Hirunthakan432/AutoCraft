# Deployment

## Vercel

AutoCraft exports its FastAPI application from `src/api/app.py`. The
`[tool.vercel]` entrypoint in `pyproject.toml` tells Vercel where to load it.

Required environment variables:

- `AUTOCRAFT_API_KEYS`: one or more comma-separated API keys. Vercel sets
  `VERCEL=1` in both Preview and Production, so API routes fail closed on
  every hosted deployment when this is missing.
- A provider credential such as `GEMINI_API_KEY` or `OPENAI_API_KEY`, or
  `AUTOCRAFT_API_MOCK=1` for a mock-only preview.
- `AUTOCRAFT_PROVIDER`: optionally select `gemini`, `openai`, `local`, or
  `mock`.

Set `AUTOCRAFT_CORS_ORIGINS` to the exact public dashboard origin(s) if
cross-origin browser requests are needed.

### Session storage

Vercel functions have ephemeral instances and their writable filesystem is
limited to temporary storage. When `VERCEL=1` and no session directory is
configured, AutoCraft uses `/tmp/autocraft/sessions` to avoid writing into the
read-only deployment bundle. This is a best-effort per-instance cache, not
durable storage: sessions may disappear between instances or cold starts.
 The `/health` endpoint reports this as `persistent_sessions: false` and
 `session_storage_scope: per_instance_tmp`.

For durable sessions across function instances, configure a managed Redis
service and set:

```env
AUTOCRAFT_SESSION_BACKEND=redis
REDIS_URL=<your Redis connection URL>
```

Do not commit secrets to this repository. Add them through the Vercel project's
Environment Variables settings and redeploy after changing them.

## Local development

```bash
python -m pip install -r requirements.txt
AUTOCRAFT_API_MOCK=1 uvicorn src.api.app:app --reload
```

## Execution safety

The command allow-list and subprocess policy are defense-in-depth only. They
are not an operating-system sandbox. Do not expose arbitrary generated-code
execution to untrusted users until it runs in a separate, least-privilege
container or VM with resource, filesystem, network, and process isolation.
