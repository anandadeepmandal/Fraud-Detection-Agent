from __future__ import annotations

import random
import threading
from collections import Counter
from datetime import datetime, timezone

from app.agents import orchestrator
from app.schemas import (
    AgentDefinition,
    AlertRecord,
    GovernanceMetrics,
    InvestigationResponse,
    NetworkEdge,
    NetworkGraph,
    NetworkNode,
    ScenarioInput,
)
from app.simulator import ScenarioSimulator


class AlertStore:
    def __init__(self, seed: int = 73621) -> None:
        self._lock = threading.RLock()
        self._random = random.Random(seed + 11)
        self.simulator = ScenarioSimulator(seed)
        self.alerts: list[AlertRecord] = []
        self.analyst_notes: dict[str, list[str]] = {}

    def bootstrap(self, count: int) -> None:
        with self._lock:
            if self.alerts:
                return
            for _ in range(count):
                self._append(self.simulator.build(), timestamp=self.simulator.timestamp())
            self.alerts.sort(key=lambda item: item.time, reverse=True)

    def _append(self, scenario: ScenarioInput, timestamp: datetime | None = None) -> AlertRecord:
        result = orchestrator.evaluate(scenario)
        suffix = self._random.randint(100000, 999999)
        status = self._initial_status(result.score)
        alert = AlertRecord(
            id=f"FD-{suffix}",
            transaction_id=f"TXN-{self._random.randint(10_000_000, 99_999_999)}",
            time=timestamp or datetime.now(timezone.utc),
            account=f"XXXXXX{self._random.randint(1000, 9999)}",
            circle=scenario.circle,
            channel=scenario.channel,
            amount=scenario.amount,
            type=result.suspected_pattern,
            score=result.score,
            risk=result.risk,
            status=status,
            segment=scenario.customer_segment,
            flags=result.reason_codes[:5],
            device=f"DV-{self._random.randint(10000, 99999)}",
            ip=f"10.{self._random.randint(0,255)}.{self._random.randint(0,255)}.{self._random.randint(1,254)}",
            beneficiary=f"BEN-{self._random.randint(100000, 999999)}",
            priority=result.priority,
            sla_minutes=result.sla_minutes,
            recommended_action=result.recommended_action,
            agent_trace=result.agent_trace,
            input_signals=scenario,
        )
        self.alerts.append(alert)
        return alert

    def _initial_status(self, score: int) -> str:
        roll = self._random.random()
        if score >= 90:
            return "Blocked" if roll < 0.55 else "Investigating"
        if score >= 70:
            return "Investigating" if roll < 0.5 else "Open"
        if score < 35 and roll < 0.25:
            return "Cleared"
        return "Open"

    def add(self, scenario: ScenarioInput) -> AlertRecord:
        with self._lock:
            alert = self._append(scenario)
            self.alerts.sort(key=lambda item: item.time, reverse=True)
            return alert

    def add_batch(self, count: int, preset: str | None = None) -> list[AlertRecord]:
        with self._lock:
            created = [self._append(self.simulator.build(preset)) for _ in range(count)]
            self.alerts.sort(key=lambda item: item.time, reverse=True)
            return created

    def list(
        self,
        risk: str | None = None,
        status: str | None = None,
        channel: str | None = None,
        fraud_type: str | None = None,
        min_amount: float = 0,
        search: str | None = None,
        limit: int = 500,
    ) -> list[AlertRecord]:
        with self._lock:
            items = list(self.alerts)
        if risk:
            items = [item for item in items if item.risk == risk]
        if status:
            items = [item for item in items if item.status == status]
        if channel:
            items = [item for item in items if item.channel == channel]
        if fraud_type:
            items = [item for item in items if item.type == fraud_type]
        if min_amount:
            items = [item for item in items if item.amount >= min_amount]
        if search:
            needle = search.lower()
            items = [
                item for item in items
                if needle in " ".join([item.id, item.transaction_id, item.account, item.circle, item.channel, item.type]).lower()
            ]
        return items[:limit]

    def get(self, alert_id: str) -> AlertRecord | None:
        with self._lock:
            return next((item for item in self.alerts if item.id == alert_id), None)

    def update_status(self, alert_id: str, status: str, note: str | None = None) -> AlertRecord | None:
        with self._lock:
            alert = self.get(alert_id)
            if alert is None:
                return None
            alert.status = status  # Pydantic validates assignment only when configured; API schema validates status.
            if note:
                self.analyst_notes.setdefault(alert_id, []).append(note)
            return alert

    def dashboard(self) -> dict:
        with self._lock:
            items = list(self.alerts)
        high = [a for a in items if a.score >= 70]
        investigated = [a for a in items if a.status in {"Investigating", "Blocked", "Cleared"}]
        blocked = [a for a in items if a.status == "Blocked"]
        type_mix = Counter(a.type for a in high)
        circle_risk = Counter()
        for item in items:
            circle_risk[item.circle] += item.score
        return {
            "transactions_scanned": len(items) * 18_457,
            "high_risk_alerts": len(high),
            "value_protected": round(sum(a.amount for a in blocked), 2),
            "alert_conversion": round((len(blocked) / len(investigated) * 100) if investigated else 0, 1),
            "median_response_seconds": 258,
            "model_health": self.governance().model_health,
            "fraud_mix": dict(type_mix.most_common()),
            "circle_risk": dict(circle_risk.most_common()),
        }

    def governance(self) -> GovernanceMetrics:
        with self._lock:
            items = list(self.alerts)
        if not items:
            return GovernanceMetrics(
                precision=0, recall=0, false_positive_rate=0, alert_conversion_rate=0,
                model_health=0, drift={}, fairness={}, review_due_days=18,
            )
        high = [a for a in items if a.score >= 70]
        blocked = [a for a in items if a.status == "Blocked"]
        cleared_high = [a for a in high if a.status == "Cleared"]
        conversion = len(blocked) / max(1, len(high))
        return GovernanceMetrics(
            precision=round(max(0.68, 0.9 - len(cleared_high) / max(1, len(high))), 3),
            recall=0.884,
            false_positive_rate=round(len(cleared_high) / max(1, len(high)), 3),
            alert_conversion_rate=round(conversion, 3),
            model_health=94.2,
            drift={"amount_psi": 0.08, "channel_psi": 0.11, "geography_psi": 0.06, "score_psi": 0.09},
            fairness={"retail_parity": 0.96, "senior_segment": 0.91, "rural_urban_review": 0.94},
            review_due_days=18,
        )

    def investigate(self, alert_id: str, question: str) -> InvestigationResponse | None:
        alert = self.get(alert_id)
        if alert is None:
            return None
        q = question.lower()
        evidence = [
            f"Composite risk score {alert.score}/100 ({alert.risk})",
            *alert.flags[:5],
            f"Amount ₹{alert.amount:,.0f} through {alert.channel}",
            f"Current case status: {alert.status}",
        ]
        if any(word in q for word in ["why", "reason", "flag"]):
            answer = (
                f"{alert.id} was prioritised because the agent ensemble produced a {alert.score}/100 score. "
                f"The strongest available reason codes are: {', '.join(alert.flags[:4]) or 'none'}. "
                "These are risk indicators, not proof of fraud."
            )
        elif any(word in q for word in ["network", "linked", "mule", "beneficiary"]):
            answer = (
                f"The simulated entity graph links account {alert.account} to beneficiary {alert.beneficiary}, "
                f"device {alert.device} and network endpoint {alert.ip}. "
                f"Mule-network evidence is {'present' if alert.input_signals.mule_link else 'not present'} in the supplied scenario."
            )
        elif any(word in q for word in ["action", "do", "recommend", "protect"]):
            answer = alert.recommended_action
        elif any(word in q for word in ["timeline", "happen", "sequence"]):
            answer = (
                "The simulated sequence is: transaction received; device, network and beneficiary features enriched; "
                "specialist agents evaluated the event; triage assigned priority; the protection agent proposed a response; "
                "the case entered the human review queue."
            )
        else:
            answer = (
                f"Case {alert.id} concerns a suspected {alert.type} event for ₹{alert.amount:,.0f}. "
                f"It is currently {alert.status} with {alert.priority} priority. "
                f"Recommended response: {alert.recommended_action}"
            )
        next_actions = [
            "Verify the customer through an authenticated SBI-controlled channel",
            "Review linked beneficiaries, devices and recent profile changes",
            "Record the analyst decision and supporting reason codes",
        ]
        if alert.risk == "Critical":
            next_actions.insert(0, "Complete urgent review within the simulated five-minute SLA")
        return InvestigationResponse(
            alert_id=alert.id,
            answer=answer,
            evidence=evidence,
            next_actions=next_actions,
            limitations=[
                "All entities and outcomes are simulated",
                "The copilot does not establish criminal intent",
                "Customer-impacting controls require authorised human and policy approval",
            ],
        )

    def network(self, alert_id: str) -> NetworkGraph | None:
        alert = self.get(alert_id)
        if alert is None:
            return None
        nodes = [
            NetworkNode(id=alert.id, label=alert.id, kind="case", risk=alert.risk),
            NetworkNode(id=alert.account, label=alert.account, kind="account", risk=alert.risk),
            NetworkNode(id=alert.device, label=alert.device, kind="device", risk="High" if alert.input_signals.new_device else "Low"),
            NetworkNode(id=alert.beneficiary, label=alert.beneficiary, kind="beneficiary", risk="Critical" if alert.input_signals.mule_link else "Medium"),
            NetworkNode(id=alert.ip, label=alert.ip, kind="ip", risk="High" if alert.input_signals.risky_ip else "Low"),
        ]
        edges = [
            NetworkEdge(source=alert.id, target=alert.account, relation="case concerns", weight=1),
            NetworkEdge(source=alert.account, target=alert.device, relation="accessed by", weight=0.9),
            NetworkEdge(source=alert.account, target=alert.beneficiary, relation="transferred to", weight=0.95),
            NetworkEdge(source=alert.device, target=alert.ip, relation="used network", weight=0.8),
        ]
        if alert.input_signals.mule_link:
            for index in range(1, 4):
                linked = f"XXXXXX{self._random.randint(1000,9999)}"
                nodes.append(NetworkNode(id=linked, label=linked, kind="account", risk="High"))
                edges.append(NetworkEdge(source=linked, target=alert.beneficiary, relation="shared beneficiary", weight=0.85 - index * 0.05))
        return NetworkGraph(nodes=nodes, edges=edges)

    @staticmethod
    def agent_definitions() -> list[AgentDefinition]:
        return [
            AgentDefinition(name="Transaction Risk Agent", purpose="Scores value, velocity, timing and beneficiary risk.", autonomy="Automatic scoring", controls=["Reason codes", "Score caps", "Threshold governance"]),
            AgentDefinition(name="Account Takeover Agent", purpose="Detects device, authentication, SIM, IP and geography anomalies.", autonomy="Automatic recommendation", controls=["No identity conclusion", "Step-up verification", "Human review"]),
            AgentDefinition(name="Mule Network Agent", purpose="Finds linked beneficiaries, young accounts and rapid fund dispersion.", autonomy="Automatic detection; human escalation", controls=["Graph evidence", "Link confidence", "Analyst confirmation"]),
            AgentDefinition(name="Alert Triage Agent", purpose="Assigns priority and review SLA.", autonomy="Automatic prioritisation", controls=["Policy thresholds", "Vulnerability escalation", "Queue audit"]),
            AgentDefinition(name="Customer Protection Agent", purpose="Recommends proportionate intervention.", autonomy="Human approval for restrictive action", controls=["Dual authorisation", "Time-limited holds", "Customer verification"]),
            AgentDefinition(name="Investigation Copilot", purpose="Explains alerts, evidence, network links and next actions.", autonomy="Human-directed", controls=["Case-grounded answers", "No proof-of-fraud claim", "Audit logging"]),
            AgentDefinition(name="Model Governance Agent", purpose="Monitors drift, false positives, fairness and overrides.", autonomy="Monitoring only", controls=["Independent validation", "Review schedule", "Champion-challenger testing"]),
        ]


store = AlertStore()
