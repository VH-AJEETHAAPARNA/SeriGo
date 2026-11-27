# ADR 0001: Streamlit-first prototype

- **Status:** Accepted
- **Decision:** Use Streamlit for the initial operator and customer demo.
- **Context:** The prototype needs an interactive workflow without a separate
  frontend build or service deployment.
- **Consequences:** UI and domain code remain separate Python modules. A future
  production frontend can replace `ui/` without changing deterministic core logic.
