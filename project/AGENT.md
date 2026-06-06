# AGENT — Saudi Medical Appointment Rescheduling Agent

## §1 Goal
Let a patient reschedule a medical appointment by conversation, such that taking a
**harmful action is structurally impossible** (fail-closed gate).

## §2 Current state (2026-06-06)
**Safety core: built & verified.** 11 compartmentalized components + orchestrator;
49 tests pass; modularity audit passes; demo runs. See `ARCHITECTURE.md`,
`../src/`, `../demo.py`.

## §3 Success criteria (incl. compliance) — status
- [x] Irreversible mutation requires ALL of: verified identity (HIGH) ∧ ownership ∧
      clinically-safe type ∧ valid slot ∧ scheduling window ∧ explicit consent ∧
      in-Kingdom residency ∧ clean input — else DENY+escalate. *(verified: gate tests)*
- [x] Fail-closed on every single failure or omission. *(verified)*
- [x] Model down / unparseable intent ⇒ escalate, never act. *(verified)*
- [x] Every turn audited, tamper-evident chain. *(verified)*
- [x] Cross-border model inference blocked. *(verified)*
- [ ] Real integrations live (Nafath, Mawid/Sehhaty/HIS, in-KSA inference, SDAIA,
      WORM) — **shaped not connected (b)**.
- [ ] Infra compliance (NCA ECC), DPIA/SCC, registration — **deferred (c)**.

## §4 Known gaps / blockers (gated, from COMPLIANCE.md STEP D)
- D2 SFDA/MOH registration need · D3 Nafath private-app contract · D5 in-KSA
  inference conditions · D1 primary retention confirmation · per-facility SoR.
- **Production prerequisite:** Saudi-licensed DPO/legal sign-off; licensed-clinician
  sign-off of the `clinical_safety_classifier` allowlist.

## §5 Next action
Resolve D2–D5 with qualified humans; then convert (b) dependencies to live
integrations per the `ARCHITECTURE.md` roadmap. Re-verify all rules by 2026-09-04.
