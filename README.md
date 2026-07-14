# SBI Fraud Detective Agent Platform

A deployable, human-supervised multi-agent fraud detection and investigation demonstration for State Bank of India use-case exploration.

> **Important:** This is an independent demonstration prototype. It is not an official SBI system. All customers, accounts, transactions, IP addresses, fraud labels, losses and model outputs are synthetic. A risk score is not proof of fraud or criminal intent.

## What is included

- FastAPI backend and responsive browser interface in one deployable service
- Transaction Risk Agent
- Account Takeover Agent
- Mule Network Agent
- Privileged Activity Agent
- Alert Triage Agent
- Customer Protection Agent
- Investigation Copilot
- Model-governance dashboard
- Simulated transaction generator covering UPI mule activity, account takeover, card-not-present fraud, loan fraud, insider misuse and benign travel
- Explainable reason codes and full agent decision traces
- Case-status workflow and CSV export
- Simulated account-device-beneficiary-IP network graph
- Render Blueprint, Dockerfile, tests and GitHub Actions workflow

## Architecture

```text
Browser UI
   |
   v
FastAPI API and static-file service
   |
   +--> Transaction Risk Agent
   +--> Account Takeover Agent
   +--> Mule Network Agent
   +--> Privileged Activity Agent
   |
   v
Alert Triage Agent
   |
   v
Customer Protection Agent
   |
   +--> Human case queue
   +--> Investigation Copilot
   +--> Governance metrics
```

The application deliberately uses deterministic, transparent rules so it runs without any external AI key and does not send case data to a third-party model. It is an agentic workflow because specialised agents independently assess different evidence domains and an orchestrator combines their outputs.

## Repository structure

```text
.
├── app/
│   ├── agents.py       # Specialist agents and orchestration
│   ├── config.py       # Environment configuration
│   ├── main.py         # FastAPI routes and static hosting
│   ├── schemas.py      # API and domain models
│   ├── simulator.py    # Fraud-scenario generation
│   └── store.py        # In-memory demo case store and copilot
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
├── render.yaml
├── Dockerfile
└── requirements.txt
```

## Run locally

### Python

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS or Linux
source .venv/bin/activate
```

Install and run:

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`. API documentation is available at `http://localhost:8000/docs`.

### Docker

```bash
docker compose up --build
```

Open `http://localhost:8000`.

## Tests

```bash
pytest -q
```

## Upload to GitHub

Create an empty GitHub repository, then run these commands from this folder:

```bash
git init
git add .
git commit -m "Initial SBI fraud agent platform"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/sbi-fraud-agent-platform.git
git push -u origin main
```

Do not commit a real `.env` file, API keys, credentials or customer data.

## Deploy on Render using the Blueprint

1. Push this folder to GitHub.
2. Sign in to Render and connect the GitHub account containing the repository.
3. Select **New +** and then **Blueprint**.
4. Choose the repository.
5. Render reads `render.yaml`, creates the Python web service and deploys it.
6. Open the generated `onrender.com` address.

The Blueprint uses:

```text
Build command: pip install -r requirements.txt
Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
Health check: /health
```

Render automatically redeploys the service after new commits to the connected branch.

## Manual Render deployment

Create a **Web Service** and configure:

- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health-check path: `/health`
- Python version: `3.13.5`

## Main API routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Render health check |
| GET | `/api/agents` | Agent definitions and controls |
| GET | `/api/dashboard` | Dashboard aggregates |
| GET | `/api/alerts` | Filterable case queue |
| POST | `/api/evaluate` | Run the agent ensemble on a scenario |
| POST | `/api/alerts` | Evaluate a scenario and create a case |
| POST | `/api/alerts/batch` | Generate simulated cases |
| PATCH | `/api/alerts/{id}` | Update case status |
| POST | `/api/investigate/{id}` | Ask the grounded investigation copilot |
| GET | `/api/network/{id}` | Retrieve a simulated entity graph |
| GET | `/api/governance` | Governance metrics |
| GET | `/api/export.csv` | Download synthetic alert data |

## Environment variables

Copy `.env.example` to `.env` for local overrides.

| Variable | Default | Description |
|---|---:|---|
| `ENVIRONMENT` | `development` | Environment label |
| `SIMULATION_SEED` | `73621` | Reproducible simulation seed |
| `INITIAL_ALERTS` | `72` | Cases generated at application start |
| `MAX_BATCH_SIZE` | `250` | Maximum generated cases per request |
| `ALLOW_API_DOCS` | `true` | Enables `/docs` and `/redoc` |

## Prototype limitations

- The case store is in memory and resets when the service restarts or redeploys.
- A single Render process is used because the in-memory state is not shared across workers.
- There is no production authentication, role-based access control or SBI identity-provider integration.
- Rules are illustrative and have not been trained or validated on SBI data.
- No regulatory reporting is submitted by the application.
- The entity graph contains simulated links only.

## Production implementation priorities

Before any use with real banking data, replace or extend the prototype with:

1. SBI SSO, multi-factor authentication and least-privilege role-based access.
2. Managed PostgreSQL or an approved case-management database with encryption and immutable audit logs.
3. Streaming ingestion through an SBI-approved event platform and an online feature store.
4. A governed entity-resolution and graph-analytics service for accounts, devices, beneficiaries, IPs and UPI identifiers.
5. Independently validated rules and models, champion-challenger testing, drift monitoring and documented thresholds.
6. Dual authorisation and time-limited controls for customer-impacting action.
7. Integration with fraud operations, AML, SOC, complaints, customer service and inter-bank escalation workflows.
8. Data-retention, privacy, model-risk, cyber-security, resilience and legal review aligned with SBI and applicable RBI requirements.
9. Red-team testing against prompt injection, data poisoning, model evasion and malicious investigator inputs if a generative model is later introduced.
10. Full observability, incident response, backup, recovery and business-continuity testing.

## Reference material

- SBI cyber-security guidance: `https://sbi.co.in/web/personal-banking/cyber-security`
- RBI Master Directions on Fraud Risk Management in Commercial Banks: `https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=12702`
- RBI guidance on unauthorised electronic banking transactions: `https://www.rbi.org.in/commonman/English/Scripts/Notification.aspx?Id=2336`
- Render FastAPI deployment: `https://render.com/docs/deploy-fastapi`

## Licence

MIT. The SBI name and marks remain the property of their respective owner. Do not present this prototype as an official SBI product.
