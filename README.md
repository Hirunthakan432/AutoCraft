# ⚡ AutoCraft

> An intelligent AI agent framework for automated software development workflows.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![CI](https://github.com/Hirunthakan432/AutoCraft/actions/workflows/python-ci.yml/badge.svg)](https://github.com/Hirunthakan432/AutoCraft/actions/workflows/python-ci.yml)

---

## Overview

**AutoCraft** is an agentic AI framework for software engineering automation: chat agents, multi-agent teams, sandboxed tools, plugins, and a web dashboard — with pluggable LLM backends.

| Capability | Status |
|------------|--------|
| Gemini / OpenAI / local (Ollama) providers | ✅ |
| Interactive CLI | ✅ |
| Web dashboard + REST API | ✅ |
| Policy-checked local tools (hosted writes/commands disabled) | ✅ |
| Unified memory (chat + facts) | ✅ |
| Multi-agent teams (Planning → Building → Debugging → Testing) | ✅ |
| Plugin marketplace | ✅ |
| Automated testing agent | ✅ |
| API key auth + persistent sessions | ✅ |

---

## Quick start

```bash
git clone https://github.com/Hirunthakan432/AutoCraft.git
cd AutoCraft
pip install -r requirements.txt
cp .env.example .env
# set GEMINI_API_KEY (and/or OPENAI_API_KEY / local URL)
```

### CLI

```bash
python -m src.main     # smoke-test
python -m src.cli      # interactive chat
pytest -v              # test suite
```

### Web dashboard (frontend site)

```bash
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000
```

Open **http://127.0.0.1:8000/**

The UI lives in `frontend/` and is served by FastAPI:

| View | Features |
|------|----------|
| **Chat** | Streaming responses, restored sessions, quick prompts, provider override |
| **Team** | Visual, configurable multi-agent pipeline with role-by-role output |
| **Test lab** | Propose and optionally run pytest with a clear result state |
| **Plugins** | Search, filter, install, enable, and disable marketplace tools |
| **Settings** | Dark/light/system theme, API access, and live runtime diagnostics |

The dashboard is dependency-free, keyboard accessible, and responsive from mobile
screens to wide desktop workspaces.

Offline UI without cloud keys:

```env
AUTOCRAFT_API_MOCK=1
```

---

## Architecture

```text
User (CLI / Browser)
        │
        ▼
   FastAPI (src/api)  +  frontend/ (static site)
        │
        ▼
 AgentController / MultiAgentOrchestrator / TestingAgent
 ├── LLMProvider ── Gemini | OpenAI | Local | Mock
 ├── AgentMemory ── history + facts (persisted on disk)
 ├── ToolSandbox ── allow-list + blocked commands
 └── PluginRegistry ── marketplace install / enable
```

### Layout

```text
AutoCraft/
├── frontend/           # Web dashboard (HTML/CSS/JS)
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── src/
│   ├── agent/          # controller, roles, orchestrator, tester
│   ├── api/            # FastAPI app, auth, session store
│   ├── core/           # Gemini client, memory
│   ├── llm/            # providers + factory
│   ├── security/       # ToolSandbox
│   ├── tools/          # workspace-safe file_ops
│   ├── plugins/        # marketplace registry
│   ├── cli.py
│   └── main.py
├── tests/
├── .github/workflows/
├── requirements.txt
└── .env.example
```

---

## Providers

| Name | Configuration |
|------|----------------|
| `gemini` (default) | `GEMINI_API_KEY`, optional `GEMINI_MODEL` |
| `openai` | `OPENAI_API_KEY`, optional `OPENAI_MODEL` |
| `local` | `LOCAL_LLM_BASE_URL`, `LOCAL_LLM_MODEL` |
| `mock` | no key (tests / offline) |

```python
from src.agent.controller import create_agent

agent = create_agent(provider="openai")  # or AUTOCRAFT_PROVIDER env
print(agent.chat("hello"))
```

---

## Multi-agent teams

Default pipeline: **Planning → Building → Debugging → Testing**  
Legacy roles remain available for custom pipelines.

```python
from src.agent.orchestrator import create_team

team = create_team(provider="gemini")
result = team.run("Add rate limiting to the API")
print(result.final)
for step in result.steps:
    print(step.role, "→", step.output[:100])
```

```bash
curl -X POST http://127.0.0.1:8000/api/team/run \
  -H 'Content-Type: application/json' \
  -d '{"goal": "Ship a health endpoint"}'
```

---

## Testing agent

```python
from src.agent.tester import TestingAgent

tester = TestingAgent(use_mock=True)
result = tester.run("cover AgentMemory", execute=False)
print(result.plan, result.command)
```

```bash
curl -X POST http://127.0.0.1:8000/api/test/run \
  -H 'Content-Type: application/json' \
  -d '{"goal": "memory module", "execute": true}'
```

---

## Plugin marketplace

Built-in catalog: `echo`, `summarize`, `lint_hint`.

```bash
curl http://127.0.0.1:8000/api/plugins
curl -X POST http://127.0.0.1:8000/api/plugins/install \
  -H 'Content-Type: application/json' -d '{"name": "summarize"}'
```

```python
from src.plugins.registry import create_default_registry

reg = create_default_registry()
reg.install("summarize")
print(reg.run("summarize", "line one\nline two"))
```

---

## REST API

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Status, provider, auth flag |
| `GET` | `/api/providers` | Backends |
| `POST` | `/api/chat` | Single-agent chat |
| `POST` | `/api/chat/stream` | Streaming chat over server-sent events |
| `GET` | `/api/session/{id}` | History / tasks |
| `POST` | `/api/session/{id}/clear` | Clear history |
| `DELETE` | `/api/session/{id}` | Delete session |
| `GET` | `/api/team/roles` | Role catalog |
| `POST` | `/api/team/run` | Multi-agent pipeline |
| `POST` | `/api/test/run` | Testing agent |
| `GET` | `/api/plugins` | Marketplace |
| `POST` | `/api/plugins/install` | Install plugin |
| `POST` | `/api/plugins/enable` | Enable plugin |
| `POST` | `/api/plugins/disable` | Disable plugin |
| `GET` | `/` | Frontend dashboard |
| `GET` | `/static/*` | Frontend assets |

### Auth & sessions

```env
# Required on Vercel Preview and Production
AUTOCRAFT_API_KEYS=replace-with-your-own-long-random-key

# JSON session files (local default)
AUTOCRAFT_SESSION_DIR=.autocraft/sessions
```

Vercel Production requires `AUTOCRAFT_API_KEYS` and a provider key
(`GEMINI_API_KEY` or `OPENAI_API_KEY`). Configure these in Vercel Project
Settings → Environment Variables; never commit them. For safe Preview demos,
set `AUTOCRAFT_API_MOCK=1` and `AUTOCRAFT_PROVIDER=mock` on the Preview target.

On Vercel, JSON sessions are per-instance temporary data. Configure
`AUTOCRAFT_SESSION_BACKEND=redis` and `REDIS_URL` for shared durable sessions.
Hosted file writes and subprocess execution are disabled until an isolated
execution worker is available.

```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: dev-key-1' \
  -d '{"message": "hello"}'
```

In the browser UI, open **Settings** to set the API key (stored in `localStorage`).

---

## Security

- Local file tools are limited to the process **workspace root**.
- Local `run_command` uses an executable allow-list, `shell=False`, a timeout, and a filtered environment.
- Hosted Vercel deployments disable file writes and subprocess execution until an isolated worker is configured.
- The command policy is defense-in-depth, **not an OS/container sandbox**. Do not expose arbitrary generated-code execution to untrusted users until it runs in a dedicated, least-privilege container or VM.
- Session IDs are validated to prevent path traversal.
- Production API routes fail closed without `AUTOCRAFT_API_KEYS`.
- Never commit `.env` or provider credentials.

---

## Roadmap

- [x] Gemini AI integration
- [x] Tool registry + ToolSandbox
- [x] Unified agent memory
- [x] AgentController workflow
- [x] Multi-provider abstraction (Gemini + OpenAI + local + Mock)
- [x] Web dashboard API
- [x] Frontend site (chat / team / test / plugins)
- [x] Multi-agent collaboration
- [x] Plugin marketplace
- [x] Automated testing agent
- [x] API auth + persistent sessions
- [ ] Richer plugin packaging (entry points / pip packages)
- [ ] Redis / DB-backed session store
- [x] Streaming chat responses (SSE)

---

## Contributing

1. Fork → feature branch  
2. Add tests  
3. Open a PR — CI must pass  

## License

[MIT](LICENSE)
