from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

RiskLevel = Literal["Low", "Medium", "High", "Critical"]
CaseStatus = Literal["Open", "Investigating", "Blocked", "Cleared"]


class ScenarioInput(BaseModel):
    amount: float = Field(default=25_000, ge=0, le=10_000_000)
    velocity_10m: int = Field(default=2, ge=0, le=100)
    distance_km: float = Field(default=15, ge=0, le=20_000)
    account_age_months: float = Field(default=36, ge=0, le=1_200)
    beneficiary_age_days: float = Field(default=60, ge=0, le=3_650)
    failed_auth_attempts: int = Field(default=0, ge=0, le=100)
    channel: str = "UPI"
    customer_segment: str = "Retail"
    new_device: bool = False
    sim_swap: bool = False
    risky_ip: bool = False
    remote_access_app: bool = False
    mule_link: bool = False
    odd_hour: bool = False
    profile_change: bool = False
    rapid_fund_dispersion: bool = False
    privileged_override: bool = False
    circle: str = "Mumbai"


class AgentStep(BaseModel):
    agent: str
    score_delta: int = 0
    confidence: float = Field(ge=0, le=1)
    summary: str
    evidence: list[str] = Field(default_factory=list)
    recommendation: str | None = None


class EvaluationResult(BaseModel):
    score: int = Field(ge=0, le=100)
    risk: RiskLevel
    suspected_pattern: str
    priority: Literal["Routine", "Standard", "Priority", "Critical"]
    sla_minutes: int
    recommended_action: str
    reason_codes: list[str]
    agent_trace: list[AgentStep]


class AlertRecord(BaseModel):
    id: str
    transaction_id: str
    time: datetime
    account: str
    circle: str
    channel: str
    amount: float
    type: str
    score: int
    risk: RiskLevel
    status: CaseStatus
    segment: str
    flags: list[str]
    device: str
    ip: str
    beneficiary: str
    priority: str
    sla_minutes: int
    recommended_action: str
    agent_trace: list[AgentStep]
    input_signals: ScenarioInput


class CreateAlertRequest(BaseModel):
    scenario: ScenarioInput


class StatusUpdate(BaseModel):
    status: CaseStatus
    analyst_note: str | None = Field(default=None, max_length=1_000)


class InvestigationRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1_000)


class InvestigationResponse(BaseModel):
    alert_id: str
    answer: str
    evidence: list[str]
    next_actions: list[str]
    limitations: list[str]


class NetworkNode(BaseModel):
    id: str
    label: str
    kind: Literal["account", "device", "beneficiary", "ip", "upi", "case"]
    risk: RiskLevel


class NetworkEdge(BaseModel):
    source: str
    target: str
    relation: str
    weight: float = Field(ge=0, le=1)


class NetworkGraph(BaseModel):
    nodes: list[NetworkNode]
    edges: list[NetworkEdge]


class AgentDefinition(BaseModel):
    name: str
    purpose: str
    autonomy: str
    controls: list[str]


class GovernanceMetrics(BaseModel):
    precision: float
    recall: float
    false_positive_rate: float
    alert_conversion_rate: float
    model_health: float
    drift: dict[str, float]
    fairness: dict[str, float]
    review_due_days: int
