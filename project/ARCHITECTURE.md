# ARCHITECTURE — Rules drive the build (regulatory-architecture §4 + §5)

> How the rules in `COMPLIANCE.md` **shape** (not just guard) the system.
> Construction law: `COMPARTMENTALIZATION.md` — one concern per unit, an
> orchestrator wires them, each unit owns its rule + its isolated test.
> The governing safety claim: **the irreversible action (mutating an appointment)
> is structurally impossible unless every gate passes — fail-closed.**

---

## The harm model (what "never a harmful action" must defeat)
1. Change the **wrong patient's** appointment → *identity* failure.
2. Move a **clinically load-bearing** appointment (chemo, dialysis, post-op,
   antenatal, pre-op) the agent shouldn't touch → *clinical-safety* failure.
3. Book a **non-existent / double-booked** slot → *system-of-record* failure.
4. **Prompt injection** via patient text drives a bad tool call → *guardrail* failure.
5. **Leak PHI** / send data cross-border to a model → *residency/output* failure.
6. Act while a binding rule is **unknown** → *fail-open* failure.

Each harm maps to a seam below that **structurally blocks it**.

---

## Seams — each owns one concern, its rule, and the harm it blocks

| Seam (unit) | Owns | Compliance cat → rule it carries | Harm blocked | Build state |
|---|---|---|---|---|
| `intake` | NL understanding (the **only** model call) → structured `RescheduleRequest` | 8 AI transparency (discloses AI, explains) | — | (a) real; model behind interface |
| `input_guardrail` | Sanitize/scan untrusted patient text before model + before tools | guardrails skill; 8 | 4 injection | (a) real (rule-based rails; classifier = (b)) |
| `identity_verifier` | Assert patient identity to required assurance | 5 Nafath assurance | 1 wrong patient | (b) real interface + stub; Nafath far-end dependency |
| `appointment_repository` | The **system of record** for slots/appointments (read + propose-write) | 1 residency, 4 audit | 3 bad slot | (b) interface + in-memory SoR; far-end = **Mawid/Sehhaty (MOH)** or hospital **HIS** (NOT NPHIES — that's claims) |
| `clinical_safety_classifier` | Rule: which appointment **types** are agent-reschedulable vs **human-only** | 9 non-medical scope | 2 clinical harm | (a) real + tested; ruleset is project data |
| `reschedule_policy_gate` | The fail-closed gate: identity ∧ clinically-safe ∧ valid-slot ∧ in-window → else **block + escalate** | 2, 5, 9 + irreversibility | 1,2,3,6 | (a) real + tested — **the core** |
| `residency_egress_guard` | Block any data/inference leaving KSA without approved mechanism | 1, 7 cross-border | 5 leak | (b) interface real, fail-closed; in-KSA inference far-end |
| `audit_log` | Append-only, tamper-evident record of every access + mutation | 4 audit, 10 ECC | forensics | (a) real (hash-chain) + tested; WORM store = (b) |
| `consent_manager` | Lawful-basis capture per purpose | 2 consent | unlawful processing | (a) real + tested |
| `escalation_exit` | The **single** structured exit → human + breach path (SDAIA 72h) | 6 breach, 9 | 2,6 | (a) real + tested; SDAIA endpoint = (b) |
| `orchestrator` | Wires all seams; owns **no** concern logic | — | monolith risk | (a) real |

---

## §5 — How each rule DROVE a design decision (not a post-hoc gate)
- **Residency (cat 1/7) →** data layer is **in-Kingdom by construction**: the
  `appointment_repository` and any datastore are region-pinned, and
  `residency_egress_guard` makes the model-inference call a seam that **fails
  closed** unless inference is asserted in-KSA. *We did not pick a convenient cloud
  region and bolt a check on top — the seam exists because the rule demands location.*
- **Identity (cat 5) →** there is a mandatory `identity_verifier` seam shaped to
  **Nafath's** integration (assurance level, hand-off), even though the far end
  isn't wired. The data model carries an assurance attribute the gate reads.
- **Clinical scope (cat 9) →** the system is **administrative-only by design**: a
  dedicated `clinical_safety_classifier` exists *so the agent cannot drift into
  clinical decisions* (which would make it SaMD / practicing medicine). Unknown
  appointment type ⇒ human-only (fail-closed).
- **Audit (cat 4) →** `audit_log` is a first-class seam every mutation must pass
  through; it's not a logging afterthought. Hash-chained for tamper-evidence.
- **Breach + AI accountability (cat 6/8) →** one `escalation_exit` so incidents and
  human-handoffs route through a single defined path with the 72h obligation encoded.
- **Retention vs deletion (cat 3) →** `consent_manager`/retention encodes that the
  **10-year medical-record retention duty overrides** a patient deletion request for
  the record itself — deletion right is honored only where no overriding duty applies.
- **Determinism (RELIABILITY) →** model touches **only** `intake`; every
  rule/decision is deterministic. Model down ⇒ degrade to human escalation, never
  autonomous action.

---

## Honesty trichotomy (never let (a) absorb (b)/(c))
- **(a) Built & verified in this system:** the safety logic — `reschedule_policy_gate`,
  `clinical_safety_classifier`, `audit_log` (hash-chain), `consent_manager`,
  `input_guardrail` (rule rails), `escalation_exit`, `orchestrator`, and isolated
  tests proving the gate is fail-closed.
- **(b) Correctly shaped, not yet connected (named external dependencies):** Nafath
  identity API; **Mawid/Sehhaty (MOH) or HIS** real appointment write-path; in-Kingdom hosted residency-compliant
  datastore; in-KSA model inference endpoint; SDAIA breach-reporting channel; WORM
  audit store; ML injection classifier.
- **(c) Deliberately deferred:** NCA ECC infra controls (MFA, network seg, patch
  mgmt) at the deployment layer; full DPIA + SDAIA-approved SCCs; production
  pen-test; SFDA/MOH registration determination (D2); exact retention period (D1).

> **Hard line (`RED_LINES.md`):** this build, when complete, is a **correctly-shaped,
> verified demonstration of the safety architecture** — NOT a deployed, compliant,
> or certified production system. Those are facts only the live integrations, the
> in-Kingdom infrastructure, and the external authorities can produce.

---

## Roadmap to a deployable compliant system
1. **Demonstration (this build):** safety core (a) + shaped interfaces (b), all
   isolated tests green; one end-to-end happy path + blocked-path runs.
2. **Legal/DPO confirmation:** resolve D1–D5 with a Saudi-licensed DPO/legal; pin
   retention; confirm SFDA/MOH registration need; confirm Nafath assurance contract.
3. **Real integrations (b→a):** Nafath; Mawid/Sehhaty (MOH) or HIS write-path; in-Kingdom datastore;
   in-KSA inference; SDAIA breach channel; WORM audit sink.
4. **Infra compliance (c→a):** implement NCA ECC controls; encryption in transit/rest;
   MFA; logging/monitoring; complete DPIA + SCCs if any residual cross-border.
5. **Assurance:** independent pen-test; SDAIA registration; clinical sign-off of the
   `clinical_safety_classifier` ruleset by a licensed clinician.
6. **Go-live gated** on 2–5 complete + re-verification of all rules (≤90 days old).
