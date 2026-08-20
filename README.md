# ORBIT — Org Brain for payment operations

AI-native workspace for a PSP: **one context layer** over tickets, alerts, merchants, runbooks and agents.

This is the second Juspay-shaped project. **TrustSwitch** is the scoring engine (JusTrust). **ORBIT** is the Xyne Spaces idea — humans and agents in a single adaptive workspace.

[![CI](https://github.com/GaneshGugulothu01/orbit/actions/workflows/ci.yml/badge.svg)](https://github.com/GaneshGugulothu01/orbit/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

<p align="center">
  <img src="docs/orbit.svg" alt="ORBIT architecture" width="960" />
</p>

---

## Why this exists

The empty repo was a placeholder (`Hi this is ganesh`). HR cannot take that to a 27 LPA Juspay loop.

Juspay’s JD names **Xyne Spaces**: unify knowledge, conversations, tickets, workflows into an **Org Brain**, then let humans and **multi-agent** systems search and act.

ORBIT is that shape, on India payment ops:

| Signal | Agents that wake | What they do |
|---|---|---|
| Flipkart ATO cluster | Investigator | Step-up, device bind, SAR-style note |
| PayU success drop | Router | Degrade the Beta arm, canary 5% |
| IRCTC refund vs capture | Recon | Hold payout, match UTR |
| All-India UPI collect spike | Investigator **+** Router | Incident room: risk and traffic in one briefing |

Agents **cite graph nodes**. They do not invent merchants. They **propose**; a human still decides. That is how a real PSP should run agents.

---

## Live Streamlit demo

```powershell
python -m streamlit run streamlit_app.py --server.port 8502
```

Local: **http://127.0.0.1:8502**

Public (Streamlit Cloud, one click after GitHub login):
[Deploy ORBIT](https://share.streamlit.io/deploy?repository=GaneshGugulothu01/orbit&branch=main&mainModule=streamlit_app.py)

Then the live link will be `https://<you-named-it>.streamlit.app` — put that on the resume as **Live Demo**.

---

## 60-second demo

```powershell
git clone https://github.com/GaneshGugulothu01/orbit.git
cd orbit
python -m venv .venv
.\.venv\Scripts\activate
pip install -e ".[dev]"
python -m orbit demo
python -m orbit serve --port 8090
```

Open **http://127.0.0.1:8090**

1. Click **UPI collect latency** — two agents in one briefing (this is the “incident” story).
2. Search `IRCTC` or `runbook`.
3. Click **PayU success rate drop** — routing control loop language, same family as Juspay’s paper.

---

## How it is built

```
signal → Org Brain (queue: risk | infra | ledger | incident)
       → specialist agents (tools = knowledge graph + runbooks)
       → synthesis briefing for the forward-deployed operator
```

- `orbit/graph.py` — NetworkX org graph (merchants, gateways, tickets, alerts, runbooks)
- `orbit/agents.py` — Investigator / Router / Recon
- `orbit/brain.py` — dispatch + synthesis
- `web/` — Control Center

No LLM key required. The “agent” is a **deterministic tool loop**. That is a feature: every briefing is replayable in an interview.

---

## Resume bullet

> Built **ORBIT**, an AI-native payment-ops workspace (Xyne-style Org Brain): a knowledge graph over merchants/tickets/runbooks and a multi-agent orchestrator (Investigator, Router, Recon) that writes cited briefings without capturing funds.

**Use with TrustSwitch:** scoring + federated HMAC mesh in one repo; operations brain in this repo. Together they cover JusTrust **and** Xyne Spaces.

---

## Form link

**https://github.com/GaneshGugulothu01/orbit**

---

## Tests

```powershell
pytest -q
```
