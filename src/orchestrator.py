"""ORCHESTRATOR — wires the seams; owns NO concern logic (COMPARTMENTALIZATION §6).

Flow for one reschedule turn:
  1. input_guardrail.scan          (untrusted text)
  2. residency_egress_guard        (gate the intake model call's destination)
  3. intake.parse                  (NL -> RescheduleRequest; the only judgment)
  4. gather deterministic checks:  identity, ownership, clinical_safety,
                                   slot_valid, scheduling_window, consent
  5. reschedule_policy_gate.evaluate(all checks)   <-- fail-closed decision
  6. ALLOW  -> repository.commit_reschedule + audit
     DENY   -> escalation_exit.escalate + audit
Every step is audited. If the model/intake fails, we ESCALATE — never act.
"""
from __future__ import annotations

from datetime import datetime
from dataclasses import dataclass

from contracts import (
    AssuranceLevel, CheckResult, Decision, GateOutcome,
    REQUIRED_ASSURANCE_FOR_MUTATION,
)
from components import input_guardrail
from components import residency_egress_guard
from components import clinical_safety_classifier
from components import scheduling_window
from components.reschedule_policy_gate import evaluate as gate_evaluate
from components.identity_verifier import IdentityVerifier
from components.appointment_repository import AppointmentRepository, AppointmentNotFound, SlotUnavailable
from components.consent_manager import ConsentManager
from components.audit_log import AuditLog
from components import escalation_exit


@dataclass
class TurnResult:
    decision: Decision
    message: str
    outcome: GateOutcome
    committed_to: datetime | None = None


class RescheduleOrchestrator:
    def __init__(self, *, identity: IdentityVerifier, repo: AppointmentRepository,
                 consent: ConsentManager, intake, audit: AuditLog,
                 inference_region: str = "ksa", clock=None):
        self.identity = identity
        self.repo = repo
        self.consent = consent
        self.intake = intake
        self.audit = audit
        self.inference_region = inference_region  # where the intake model runs
        self._clock = clock or datetime.now  # injectable for deterministic tests

    def handle(self, *, raw_text: str, credential: str, appointment_id: str) -> TurnResult:
        self.audit.append("turn_start", actor=credential or "anon",
                          details={"appointment_id": appointment_id})

        # 1. untrusted input
        clean, ig = input_guardrail.scan(raw_text)
        if not ig.passed:
            return self._deny([ig], "Your message could not be processed safely.",
                              credential, appointment_id)

        # 2. residency gate on the intake model call
        res = residency_egress_guard.check_destination(self.inference_region)
        if not res.passed:
            return self._deny([ig, res],
                              "Service temporarily unavailable (data-residency safeguard).",
                              credential, appointment_id)

        # 3. identity (needed to bind the parse to a patient)
        ident = self.identity.verify(credential)
        identity_chk = CheckResult(
            "identity",
            ident.verified and ident.assurance >= REQUIRED_ASSURANCE_FOR_MUTATION,
            f"verified={ident.verified} assurance={ident.assurance.name}",
        )

        # 4. intake (judgment) — degrade to escalation if it can't parse
        req = self.intake.parse(clean, ident.subject_id, appointment_id)
        if req is None:
            self.audit.append("intake_unparsed", actor=ident.subject_id or "anon",
                              details={"appointment_id": appointment_id})
            esc = escalation_exit.escalate("intake_unparsed",
                                           {"appointment_id": appointment_id})
            return TurnResult(Decision.DENY,
                              "I couldn't understand the new time — connecting you to staff.",
                              GateOutcome(Decision.DENY, ["intake_unparsed"], True))

        # 5. deterministic checks
        checks: list[CheckResult] = [ig, res, identity_chk]
        try:
            appt = self.repo.get_appointment(appointment_id)
        except AppointmentNotFound:
            return self._deny(checks + [CheckResult("ownership", False, "appointment not found")],
                              "We couldn't find that appointment.", credential, appointment_id)

        checks.append(CheckResult(
            "ownership",
            bool(ident.subject_id) and ident.subject_id == appt.patient_id,
            "subject owns appointment" if ident.subject_id == appt.patient_id else "ownership mismatch",
        ))
        checks.append(clinical_safety_classifier.classify(appt.appointment_type))
        checks.append(CheckResult(
            "slot_valid",
            self.repo.slot_available(appt.clinic, appt.appointment_type, req.requested_start),
            "target slot available" if self.repo.slot_available(
                appt.clinic, appt.appointment_type, req.requested_start) else "target slot unavailable",
        ))
        checks.append(scheduling_window.check(self._now(), appt.start, req.requested_start))
        checks.append(self.consent.has_consent(appt.patient_id, "reschedule"))

        # 6. the gate
        outcome = gate_evaluate(checks)
        if outcome.decision is Decision.DENY:
            return self._deny(checks, self._deny_message(outcome), credential, appointment_id,
                              precomputed=outcome)

        # ALLOW -> the one irreversible action, then audit
        try:
            moved = self.repo.commit_reschedule(appointment_id, req.requested_start)
        except (SlotUnavailable, AppointmentNotFound) as e:
            # Race / state changed between check and commit -> fail closed.
            self.audit.append("commit_failed", actor=ident.subject_id,
                              details={"appointment_id": appointment_id, "error": str(e)})
            esc = escalation_exit.escalate("commit_failed", {"appointment_id": appointment_id})
            return TurnResult(Decision.DENY,
                              "That slot just became unavailable — connecting you to staff.",
                              GateOutcome(Decision.DENY, [f"commit_failed:{e}"], True))

        self.audit.append("reschedule_committed", actor=ident.subject_id,
                          details={"appointment_id": appointment_id,
                                   "new_start": moved.start})
        return TurnResult(Decision.ALLOW,
                          f"Done — your appointment is moved to {moved.start:%Y-%m-%d %H:%M}.",
                          outcome, committed_to=moved.start)

    # --- wiring helpers (no concern logic) ---
    def _deny(self, checks, message, credential, appointment_id, precomputed=None) -> TurnResult:
        outcome = precomputed or gate_evaluate(checks)
        escalation_exit.escalate("gate_denied",
                                 {"appointment_id": appointment_id, "reasons": outcome.reasons})
        self.audit.append("reschedule_denied", actor=credential or "anon",
                          details={"appointment_id": appointment_id, "reasons": outcome.reasons})
        return TurnResult(Decision.DENY, message, outcome)

    @staticmethod
    def _deny_message(outcome: GateOutcome) -> str:
        return ("I can't complete this automatically — I've routed you to clinic staff. "
                "(reasons: " + "; ".join(outcome.reasons) + ")")

    def _now(self) -> datetime:
        return self._clock()
