# SeriGo

**Build 2036 submission (Frontier 01: Applied AI & Agentic Intelligence).**

SeriGo is a prototype for delivery operations on e-commerce platforms. It checks
addresses before dispatch, plans riders around customer availability, handles
missed deliveries with a fixed fallback order, and sends emergency exceptions to
a human reviewer. Agents and AI helpers suggest; deterministic code and people
decide.

> All data is synthetic. Customers, addresses, riders, and messages are generated
> for the demo. Nothing is sent to a real phone, WhatsApp account, or courier.

## What it does

| Stage | What happens | Built with |
|---|---|---|
| Booking | Customer books a window, optional secondary address with consent | Streamlit form, SQLite |
| Address check | Normalizes address, scores quality, flags problems | Rule-based scoring |
| Dispatch | Assigns deliveries to riders within capacity | Greedy planner |
| Routing | Orders each rider's stops | Nearest-neighbour route |
| Risk | Flags stops likely to fail | Weighted formula |
| Attempt | Records delivered or not available, at primary or secondary address | Delivery-flow rules |
| Fallback | Primary missed: confirmed secondary, else fallback options | Deterministic ladder |
| Loss | Secondary also missed: recorded as lost, no automatic refund | Delivery-flow rules |
| Exception review | Upload PDF, JPG, or PNG evidence; human approves or rejects | Upload checks, review queue |
| Messages | Simulated WhatsApp-style messages for each event | Fixed templates, audit log |

### Rules the system follows

- **Secondary address** is used only if the customer consented at booking and
  confirmed it on the delivery day.
- **Missed secondary address** is recorded as a loss. Any refund is a human decision.
- **Evidence** must be an uploaded document. Files are checked for type, size
  (5 MB maximum), and content signature. The app cannot confirm a document is
  genuine; the reviewer does that.
- **Agents** cannot approve exceptions, issue refunds, or contact customers.
- **Reattempts** are capped by configuration.

## Quick start (Windows PowerShell)

```powershell
.\scripts\setup.ps1
.\scripts\run_app.ps1
```

Then open http://localhost:8501.

Copy `.env.example` to `.env` if you want to change settings. Never commit `.env`.

## Run the tests and checks

```powershell
.\scripts\run_tests.ps1
```

This runs pytest (42 tests) and Ruff.

## Run the evaluation

```powershell
.\scripts\run_eval.ps1
```

It compares the planner without fallback rules against the full rules on the same
seeded synthetic day, and prints the metrics table.

## Demo walkthrough

See [docs/demo_script.md](docs/demo_script.md).

## Optional LLM support

The core workflow runs with no API key. Optional LLM helpers (address parsing,
evidence summaries) are off by default and are set in `.env`. They only produce
suggestions with strict output checks.

## Project layout

```text
core/        deterministic rules: address, planner, routing, risk, delivery flow, evidence
agents/      optional LLM helpers with step limits and schema checks
storage/     SQLite schema, migrations, repositories
ui/          Streamlit tabs and styling
data/        synthetic data generator
evaluation/  baseline comparison and metrics
tests/       unit and storage tests
docs/        architecture diagram, demo script, impact case, decision records
scripts/     PowerShell setup, run, test, and evaluation helpers
```

## Not built (future scope)

These are planned, not implemented.

- Real courier, marketplace, or payment integrations (Amazon, Flipkart, Meesho, Myntra APIs)
- Live WhatsApp, SMS, or voice messages
- Live GPS tracking and real map routing
- Machine-learning risk models trained on real delivery history
- PostgreSQL and PostGIS, Redis, background workers, and Kubernetes deployment
- Native Android or iOS apps

## Limits

- Evaluation uses synthetic data, so results show the logic, not real-world performance.
- Demo address coordinates come from a fixed lookup table.
- The uploaded-document check confirms file format only.

## Licence

Apache-2.0. See [LICENSE](LICENSE).
