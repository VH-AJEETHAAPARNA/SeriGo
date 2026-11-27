# SeriGo

SeriGo is a small delivery-operations prototype for address checks, rider
batching, route ordering, delivery-risk flags, and evidence-backed exception
review. The core workflow is deterministic; optional LLM helpers are disabled by
default and cannot make exception decisions.

## Quick start (Windows PowerShell)

```powershell
.\scripts\setup.ps1
.\scripts\run_app.ps1
```

The app opens in Streamlit. To run tests and the synthetic evaluation:

```powershell
.\scripts\run_tests.ps1
.\scripts\run_eval.ps1
```

Copy `.env.example` to `.env` if setup has not already done so. The default
provider is `none`; Gemini and Claude adapters require their respective API keys.
Never commit `.env` or real credentials.

## Project structure

- `core/`: deterministic domain models and planning functions.
- `agents/`: optional, step-limited LLM helpers and prompt templates.
- `storage/`: SQLite schema and repositories.
- `data/`: seeded synthetic data and a fixed demo CSV.
- `ui/`: Streamlit views, styling, and assets.
- `evaluation/`: reproducible demo metrics.
- `tests/`: focused domain and agent-guardrail tests.
- `docs/`: demo guide, impact assumptions, and architecture decision.

![SeriGo architecture](docs/architecture.png)

## Notes

This is a demo, not a production routing or dispatch system. Coordinates and
addresses are synthetic, route ordering is nearest-neighbour rather than
traffic-aware, and the impact case is illustrative only.
