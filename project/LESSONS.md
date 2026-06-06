# LESSONS — durable rules (MISTAKE_ENGINE graduates)

### L-001 — Verify the integration target from a current authoritative source; never bind from memory
- **First seen:** 2026-06-06 · **Recurrences:** 0 · **Status:** ENFORCED
- **INSTANCE:** Initial architecture named **NPHIES** as the appointment system of
  record. Research showed NPHIES is the **insurance/claims** exchange; appointments
  live in **Mawid/Sehhaty (MOH)** or a hospital HIS.
- **CLASS:** Any external system/registry/identity an agent integrates with — the
  target is project-specific and not knowable from training data.
- **INVARIANT:** The system-of-record / authority / endpoint a regulated build binds
  to is confirmed from a current authoritative source before the binding is made;
  an unconfirmed target is an OPEN item, gated — never assumed. (Generalizes the
  `RED_LINES.md` "never invent an external rule" line to external *targets*.)
- **OWNING UNIT:** `project/TOOL_REGISTRY.md` (each instance carries its data source
  + status; far-ends stay `planned (b)` until verified) + `project/COMPLIANCE.md`
  STEP D (the target is a tracked OPEN item until confirmed).
- **GUARDRAIL:** TOOL_REGISTRY explicit note "NPHIES is NOT the appointment SoR";
  `appointment_sor` data source names Mawid/Sehhaty/HIS; D4 records remaining
  per-facility confirmation.
