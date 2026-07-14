from __future__ import annotations

import csv
import io
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.agents import orchestrator
from app.config import settings
from app.schemas import (
    AlertRecord,
    CreateAlertRequest,
    EvaluationResult,
    GovernanceMetrics,
    InvestigationRequest,
    InvestigationResponse,
    NetworkGraph,
    ScenarioInput,
    StatusUpdate,
)
from app.store import store

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    store.bootstrap(settings.initial_alerts)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Human-supervised multi-agent fraud detection and investigation demonstration using synthetic data.",
    docs_url="/docs" if settings.allow_docs else None,
    redoc_url="/redoc" if settings.allow_docs else None,
    lifespan=lifespan,
)


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api/") else "public, max-age=300"
    return response


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "environment": settings.environment, "alerts": len(store.alerts)}


@app.get("/api/agents")
def agents():
    return store.agent_definitions()


@app.get("/api/dashboard")
def dashboard() -> dict:
    return store.dashboard()


@app.get("/api/alerts", response_model=list[AlertRecord])
def list_alerts(
    risk: str | None = None,
    status: str | None = None,
    channel: str | None = None,
    fraud_type: str | None = None,
    min_amount: float = Query(default=0, ge=0),
    search: str | None = None,
    limit: int = Query(default=500, ge=1, le=1_000),
):
    return store.list(risk, status, channel, fraud_type, min_amount, search, limit)


@app.get("/api/alerts/{alert_id}", response_model=AlertRecord)
def get_alert(alert_id: str):
    alert = store.get(alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@app.post("/api/evaluate", response_model=EvaluationResult)
def evaluate(scenario: ScenarioInput):
    return orchestrator.evaluate(scenario)


@app.post("/api/alerts", response_model=AlertRecord, status_code=201)
def create_alert(request: CreateAlertRequest):
    return store.add(request.scenario)


@app.post("/api/alerts/batch", response_model=list[AlertRecord], status_code=201)
def create_batch(
    count: int = Query(default=25, ge=1, le=settings.max_batch_size),
    preset: str | None = None,
):
    return store.add_batch(count=count, preset=preset)


@app.patch("/api/alerts/{alert_id}", response_model=AlertRecord)
def update_alert(alert_id: str, update: StatusUpdate):
    alert = store.update_status(alert_id, update.status, update.analyst_note)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@app.post("/api/investigate/{alert_id}", response_model=InvestigationResponse)
def investigate(alert_id: str, request: InvestigationRequest):
    result = store.investigate(alert_id, request.question)
    if result is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return result


@app.get("/api/network/{alert_id}", response_model=NetworkGraph)
def network(alert_id: str):
    result = store.network(alert_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return result


@app.get("/api/governance", response_model=GovernanceMetrics)
def governance():
    return store.governance()


@app.get("/api/export.csv")
def export_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Alert ID", "Transaction ID", "Time", "Masked Account", "Circle", "Channel", "Amount INR",
        "Suspected Pattern", "Risk", "Score", "Status", "Priority", "SLA Minutes", "Signals",
    ])
    for item in store.list(limit=1_000):
        writer.writerow([
            item.id, item.transaction_id, item.time.isoformat(), item.account, item.circle, item.channel,
            item.amount, item.type, item.risk, item.score, item.status, item.priority, item.sla_minutes,
            "|".join(item.flags),
        ])
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="sbi-fraud-simulated-alerts.csv"'},
    )


@app.get("/{path:path}", include_in_schema=False)
def spa_fallback(path: str):
    candidate = STATIC_DIR / path
    if candidate.is_file() and STATIC_DIR in candidate.resolve().parents:
        return FileResponse(candidate)
    return FileResponse(STATIC_DIR / "index.html")
