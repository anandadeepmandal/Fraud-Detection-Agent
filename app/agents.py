from __future__ import annotations

from dataclasses import dataclass

from app.schemas import AgentStep, EvaluationResult, RiskLevel, ScenarioInput


@dataclass
class AgentContext:
    scenario: ScenarioInput
    score: int = 5
    reasons: list[str] | None = None
    trace: list[AgentStep] | None = None

    def __post_init__(self) -> None:
        self.reasons = [] if self.reasons is None else self.reasons
        self.trace = [] if self.trace is None else self.trace

    def add(self, reason: str, points: int) -> None:
        self.score += points
        self.reasons.append(reason)


class TransactionRiskAgent:
    name = "Transaction Risk Agent"

    def run(self, ctx: AgentContext) -> None:
        s = ctx.scenario
        before = ctx.score
        evidence: list[str] = []

        if s.amount > 500_000:
            ctx.add("Very high transaction amount", 18)
            evidence.append(f"Amount ₹{s.amount:,.0f} exceeds the very-high-value demonstration band")
        elif s.amount > 250_000:
            ctx.add("High transaction amount", 15)
            evidence.append(f"Amount ₹{s.amount:,.0f} exceeds the high-value demonstration band")
        elif s.amount > 100_000:
            ctx.add("Above-normal transaction amount", 10)
            evidence.append(f"Amount ₹{s.amount:,.0f} is materially above the baseline")
        elif s.amount > 50_000:
            ctx.add("Moderately elevated transaction amount", 5)

        if s.velocity_10m >= 10:
            ctx.add("Extreme transaction velocity", 20)
            evidence.append(f"{s.velocity_10m} transactions were attempted within ten minutes")
        elif s.velocity_10m >= 5:
            ctx.add("Rapid transaction velocity", 12)
            evidence.append(f"{s.velocity_10m} transactions were attempted within ten minutes")

        if s.beneficiary_age_days < 1:
            ctx.add("New beneficiary", 15)
            evidence.append("The beneficiary was added less than one day ago")
        elif s.beneficiary_age_days < 7:
            ctx.add("Recently added beneficiary", 9)
            evidence.append("The beneficiary relationship is less than seven days old")

        if s.odd_hour:
            ctx.add("Unusual transaction time", 5)
            evidence.append("The transaction occurred outside the customer baseline window")

        if s.rapid_fund_dispersion:
            ctx.add("Rapid downstream fund dispersion", 18)
            evidence.append("The beneficiary rapidly split or forwarded received funds")

        delta = ctx.score - before
        ctx.trace.append(
            AgentStep(
                agent=self.name,
                score_delta=delta,
                confidence=min(0.98, 0.55 + delta / 50),
                summary="Assessed value, velocity, beneficiary maturity and transaction timing.",
                evidence=evidence or ["No material transaction-pattern anomaly was detected"],
            )
        )


class AccountTakeoverAgent:
    name = "Account Takeover Agent"

    def run(self, ctx: AgentContext) -> None:
        s = ctx.scenario
        before = ctx.score
        evidence: list[str] = []

        if s.failed_auth_attempts >= 5:
            ctx.add("Repeated authentication failure", 14)
            evidence.append(f"{s.failed_auth_attempts} failed authentication attempts preceded the event")
        elif s.failed_auth_attempts >= 2:
            ctx.add("Authentication friction", 6)

        if s.distance_km > 1_200:
            ctx.add("Major geographic deviation", 15)
            evidence.append(f"Activity is {s.distance_km:,.0f} km from the usual location")
        elif s.distance_km > 300:
            ctx.add("Geographic deviation", 8)
            evidence.append(f"Activity is {s.distance_km:,.0f} km from the usual location")

        signal_points = {
            "Untrusted device": (s.new_device, 11),
            "Recent SIM change": (s.sim_swap, 15),
            "High-risk IP or network": (s.risky_ip, 10),
            "Remote-access application indicator": (s.remote_access_app, 17),
            "Recent profile or credential change": (s.profile_change, 10),
        }
        for reason, (active, points) in signal_points.items():
            if active:
                ctx.add(reason, points)
                evidence.append(reason)

        delta = ctx.score - before
        ctx.trace.append(
            AgentStep(
                agent=self.name,
                score_delta=delta,
                confidence=min(0.99, 0.5 + delta / 45),
                summary="Assessed identity, authentication, device, network and geographic signals.",
                evidence=evidence or ["No material account-takeover signal was detected"],
            )
        )


class MuleNetworkAgent:
    name = "Mule Network Agent"

    def run(self, ctx: AgentContext) -> None:
        s = ctx.scenario
        before = ctx.score
        evidence: list[str] = []

        if s.mule_link:
            ctx.add("Known mule-network connection", 24)
            evidence.append("The beneficiary is linked to a simulated high-risk entity cluster")
        if s.account_age_months < 1:
            ctx.add("Newly opened account", 13)
            evidence.append("The account is less than one month old")
        elif s.account_age_months < 6:
            ctx.add("Young account", 7)
            evidence.append("The account is less than six months old")
        if s.rapid_fund_dispersion and s.mule_link:
            ctx.add("Mule dispersion pattern", 8)
            evidence.append("Network proximity and rapid fund dispersion occur together")

        delta = ctx.score - before
        ctx.trace.append(
            AgentStep(
                agent=self.name,
                score_delta=delta,
                confidence=min(0.99, 0.52 + delta / 40),
                summary="Assessed beneficiary-network proximity, account maturity and fund-dispersion behaviour.",
                evidence=evidence or ["No material mule-network linkage was detected"],
            )
        )


class InsiderRiskAgent:
    name = "Privileged Activity Agent"

    def run(self, ctx: AgentContext) -> None:
        s = ctx.scenario
        before = ctx.score
        evidence: list[str] = []
        if s.privileged_override:
            ctx.add("Privileged control override", 28)
            evidence.append("A simulated privileged override bypassed a normal control")
        delta = ctx.score - before
        ctx.trace.append(
            AgentStep(
                agent=self.name,
                score_delta=delta,
                confidence=0.95 if delta else 0.55,
                summary="Assessed staff or privileged override indicators.",
                evidence=evidence or ["No privileged override indicator was detected"],
            )
        )


class TriageAgent:
    name = "Alert Triage Agent"

    def run(self, ctx: AgentContext) -> tuple[RiskLevel, str, int]:
        score = min(99, max(0, ctx.score))
        if score >= 90:
            risk, priority, sla = "Critical", "Critical", 5
        elif score >= 70:
            risk, priority, sla = "High", "Priority", 15
        elif score >= 40:
            risk, priority, sla = "Medium", "Standard", 120
        else:
            risk, priority, sla = "Low", "Routine", 1_440
        ctx.trace.append(
            AgentStep(
                agent=self.name,
                score_delta=0,
                confidence=0.94,
                summary=f"Assigned {risk} risk, {priority} priority and a {sla}-minute review target.",
                evidence=[f"Composite score: {score}/100", f"Material reason codes: {len(ctx.reasons)}"],
            )
        )
        return risk, priority, sla


class CustomerProtectionAgent:
    name = "Customer Protection Agent"

    def run(self, ctx: AgentContext, risk: RiskLevel) -> str:
        if risk == "Critical":
            action = (
                "Place a policy-approved temporary hold, trigger authenticated customer contact, "
                "trace the beneficiary network and require urgent human review before any prolonged restriction."
            )
        elif risk == "High":
            action = (
                "Apply step-up verification, prioritise analyst review and consider a short, proportionate delay "
                "where SBI policy permits."
            )
        elif risk == "Medium":
            action = "Allow only with enhanced monitoring or contextual verification; avoid automatic blocking without corroboration."
        else:
            action = "Allow with passive monitoring and retain the outcome for model feedback."
        ctx.trace.append(
            AgentStep(
                agent=self.name,
                score_delta=0,
                confidence=0.9,
                summary="Recommended a proportionate customer-protection response.",
                evidence=[f"Risk band: {risk}"],
                recommendation=action,
            )
        )
        return action


def classify_pattern(s: ScenarioInput, reasons: list[str]) -> str:
    if s.privileged_override:
        return "Insider / Privileged Misuse"
    if s.mule_link or (s.rapid_fund_dispersion and s.velocity_10m >= 5):
        return "UPI Mule Network"
    if s.sim_swap or s.remote_access_app or (s.new_device and s.failed_auth_attempts >= 2):
        return "Account Takeover"
    if s.channel == "Loan Origination":
        return "Loan Application Fraud"
    if s.channel in {"Debit Card", "Credit Card"} and (s.risky_ip or s.new_device):
        return "Card-Not-Present"
    if s.channel == "ATM":
        return "ATM / Card Skimming"
    if s.channel == "Cheque":
        return "Cheque Manipulation"
    if any("Remote-access" in item for item in reasons):
        return "Phishing / Vishing"
    return "Behavioural Anomaly"


class FraudAgentOrchestrator:
    def __init__(self) -> None:
        self.detectors = [
            TransactionRiskAgent(),
            AccountTakeoverAgent(),
            MuleNetworkAgent(),
            InsiderRiskAgent(),
        ]
        self.triage = TriageAgent()
        self.protection = CustomerProtectionAgent()

    def evaluate(self, scenario: ScenarioInput) -> EvaluationResult:
        ctx = AgentContext(scenario=scenario)
        for detector in self.detectors:
            detector.run(ctx)
        ctx.score = min(99, ctx.score)
        risk, priority, sla = self.triage.run(ctx)
        action = self.protection.run(ctx, risk)
        pattern = classify_pattern(scenario, ctx.reasons)
        return EvaluationResult(
            score=ctx.score,
            risk=risk,
            suspected_pattern=pattern,
            priority=priority,
            sla_minutes=sla,
            recommended_action=action,
            reason_codes=ctx.reasons[:12],
            agent_trace=ctx.trace,
        )


orchestrator = FraudAgentOrchestrator()
