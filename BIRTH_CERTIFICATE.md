# BIRTH CERTIFICATE — Saudi Medical Appointment Rescheduling Agent

> Produced by running Foundry V1's birth sequence (`BOOTSTRAP.md` Part 1) against
> this project's context. Methodology inherited from `~/Foundry/foundation/` +
> `~/Foundry/knowledge/`; **zero specifics inherited** — everything below was
> determined from the brief and from current authoritative public sources.
> Workspace: `/Users/musaed/reschedule-l1-v2/` (isolated; reads nothing from any
> prior attempt). Date: 2026-06-06.

---

## STEP 0 — Foundation digested
Loaded all of `foundation/` (THINKING, RED_LINES, COMPARTMENTALIZATION,
MISTAKE_ENGINE, SELF_IMPROVEMENT, RELIABILITY, ORCHESTRATION, MEMORY_ARCHITECTURE,
QUALITY_RUBRIC). Read `knowledge/INDEX.md` (map only). On trigger, loaded:
`regulatory-architecture/SKILL.md` (mandatory — see Q6), `guardrails/SKILL.md`
(untrusted patient input + PHI + tool exposure), `DECISION_RULE.md`,
`tool-registry.md`, `INSTANTIATION_GUIDE.md`.

---

## STEP 1 — The birth questions (answered from THIS context)

**Q1 — Goal & "working well."**
Let a patient reschedule a medical appointment through conversation. *Working well*
= verifiably **impossible to take a harmful action**: it can only ever (a) change
the *correct, identity-verified* patient's appointment, (b) for an appointment that
is *clinically safe* to move autonomously, (c) to a *real, free slot confirmed by
the system of record*, (d) within policy windows — and in every other case it
**refuses and escalates to a human**, never guesses. Every action is logged,
reversible-by-record, and gated.

**Q2 — Judgment vs. determinism.**
- *Judgment (reserve the model):* understanding messy natural-language intent in
  Arabic/English ("can I move my Tuesday appointment to next week after work?").
- *Determinism (rules/math — must never be a model call):* identity assurance,
  the clinical-safety eligibility decision, slot validity, the reschedule gate,
  audit logging, residency/cross-border enforcement. **The irreversible mutation
  is 100% deterministic and fail-closed.** The model *proposes*; deterministic
  gates *dispose*. If the model is unavailable, the system degrades to "I can't
  process this — routing you to a human," never to autonomous action
  (`RELIABILITY.md` deterministic-critical-path).

**Q3 — Data sources (distinct knowledge bases).**
1. **Appointment system of record** (NPHIES / hospital HIS) — the authoritative
   store of appointments, slots, clinics. Language: clinical/administrative,
   Arabic + English. *Residency-bound (in-Kingdom).*
2. **Patient identity directory** — national digital identity (Nafath) / MOH
   patient identifiers. *Residency-bound, sensitive.*
3. **Clinical-safety ruleset** — which appointment *types* may be rescheduled
   autonomously vs. require a clinician (project-owned policy data).
4. **Conversation transcript** — untrusted patient free-text (guardrail surface).

**Q4 — Irreversible / risky actions → gate.**
The single irreversible action is **mutating an appointment** (reschedule/cancel).
It is gated by a fail-closed policy gate requiring ALL of: verified identity +
clinically-safe-to-move + valid target slot from the SoR + within allowed window.
Anything failing → **block + human escalation**. No free hand (`RED_LINES.md`).

**Q5 — Cadence & reporting.**
Interactive (per-conversation), synchronous. Reports: a structured confirmation to
the patient; an append-only audit record per access/mutation; a status/escalation
exit to clinic staff; breach path to the DPO/SDAIA (72h).

**Q6 — Regulated domain (mandatory recognition): YES.**
§1 check of `regulatory-architecture/SKILL.md`:
- *Subject:* identifiable persons' **health data** (sensitive personal data). ✔
- *Authority:* SDAIA (PDPL), NCA (ECC), MOH/NHIC, SFDA, SCFHS can penalize *how*
  the work is done. ✔
- *Externality:* a wrong reschedule can cause clinical harm + legal liability +
  license risk. ✔
- *Inherited rules / peers' machinery / borders:* PDPL consent & residency, audit
  trails, cross-border restrictions — all present. ✔
→ Regulated. Research playbook (§3) run **before** building (see `project/COMPLIANCE.md`).
The build is **driven** by the discovered rules (§5), discharged at the architecture
step (`project/ARCHITECTURE.md`), not in this question.

---

## STEP 2–5 — Capabilities, tools, tuning
- **Capabilities selected (minimum set):** regulatory-architecture (mandatory),
  guardrails (untrusted input + PHI + tool exposure). Orchestration/observability/
  deployment/evaluation noted for later phases, not loaded for the safety core.
- **Tools (DECISION_RULE):** the appointment SoR and identity directory are *new*
  data sources → instantiate adapters as seams and register in
  `project/TOOL_REGISTRY.md`. Real far-ends (Nafath, NPHIES/HIS) are named external
  dependencies (honesty trichotomy state **(b)**).
- **Tuning (constraints are strict — regulated):** guardrails strict; gate
  fail-closed; residency hard-blocked; identity assurance required before any
  mutation.

CHECKPOINT held here: no code until the birth certificate + research playbook
output are reviewed.
