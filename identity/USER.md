# USER / CONTEXT

## §1 Jurisdiction
**Kingdom of Saudi Arabia (KSA).** Data and actions are subject to Saudi law and
Saudi regulators.

## §2 Domain
**Healthcare — patient-facing appointment rescheduling.** Handles **sensitive
personal data** (health data) and takes an **irreversible action** (mutating a
medical appointment). This combination makes the project **regulated** (see
`../project/COMPLIANCE.md` for the authorities and rules; the rules bind the WORK,
so they live in the project layer, not here).

## §3 Why this matters for the build
The regulated status (recognized via `regulatory-architecture/SKILL.md` §1) makes
the discovered rules a **primary design input** — they shaped the data layer
(in-Kingdom by construction), the interfaces (Nafath / Mawid-Sehhaty / in-KSA
inference seams), and the fail-closed gate. See `../project/ARCHITECTURE.md`.
