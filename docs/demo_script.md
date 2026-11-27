# Six-step demo

1. Open **Customer** and book a delivery with a deliberately incomplete address.
2. Show the deterministic address quality score and explain why it is flagged.
3. Switch to **Dispatch** and plan the eligible bookings against rider capacity.
4. Review the stable batch assignment and nearest-neighbour route preview.
5. Open **Exception review** and submit an exception without evidence to show the guardrail.
6. Add evidence and a reviewer note, record a human decision, then run `scripts/run_eval.ps1`.

LLM features are optional and disabled by default; the demo works without API keys.
