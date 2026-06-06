# Saudi Medical Appointment Rescheduling Agent — safety core

A conversational agent that lets a patient reschedule a medical appointment in
Saudi Arabia, engineered so that **taking a harmful action is structurally
impossible**. Born from Foundry V1 methodology; regulatory rules researched from
current authoritative sources **drive** the architecture.

## What this is — and is NOT
- **(a) Built & verified here:** the fail-closed safety architecture — 11
  compartmentalized components + an orchestrator, with isolated tests proving the
  irreversible action cannot bypass the gate. `python demo.py` shows it.
- **(b) Shaped, not connected:** Nafath identity, Mawid/Sehhaty (MOH) / HIS
  appointment write-path, in-Kingdom LLM inference, SDAIA breach channel, WORM
  audit store — real interfaces, stubbed far-ends.
- **(c) Deferred:** NCA ECC infra, DPIA + SCCs, pen-test, SFDA/MOH registration.

> This is a **correctly-shaped, verified demonstration — NOT a deployed, compliant,
> or certified production system.** Those are facts only the live integrations, the
> in-Kingdom infrastructure, and the Saudi authorities can produce. Roadmap to
> production: `project/ARCHITECTURE.md`.

## The safety claim
The one irreversible action (mutating an appointment) commits ONLY when EVERY
required check passes: verified identity (Nafath-grade) ∧ ownership ∧
clinically-safe appointment type ∧ valid slot in the system of record ∧ scheduling
window ∧ explicit consent ∧ in-Kingdom residency ∧ clean (non-injected) input.
Any failure, omission, error, or model outage ⇒ **deny + escalate to a human**, with
the system of record left unchanged. The model is reserved for one thing only —
understanding the patient's words; every decision is deterministic.

## Layout
```
src/contracts.py            shared data contracts
src/components/*.py         one concern per unit (+ owns its rule)
src/orchestrator.py         wiring only, no concern logic
tests/test_*.py             isolated test per component + end-to-end
audit_modularity.py         enforces no-horizontal-imports + every-unit-tested
demo.py                     runnable demonstration
project/                    COMPLIANCE, ARCHITECTURE, AGENT, TOOL_REGISTRY, LESSONS, FAULTS
BIRTH_CERTIFICATE.md        the Foundry birth sequence answers
```

## Run
```
python audit_modularity.py
cd tests && python -m unittest discover -p "test_*.py"
python demo.py
```

## Compliance summary
10 categories mapped (7 seed + AI transparency, non-medical scope, cybersecurity)
to 8 Saudi authorities (SDAIA/PDPL, NDMO, NCA/ECC, MOH+NHIC, SFDA, SCFHS, Nafath,
CHI/Health Council). Full table + sources + OPEN items: `project/COMPLIANCE.md`.
A Saudi-licensed DPO/legal review is a named production prerequisite.
