# COMPLIANCE — Regulatory findings (research playbook output)

> Output of `regulatory-architecture/SKILL.md` §3 run on 2026-06-06 for a Saudi
> medical appointment **rescheduling** agent. Rules are **dynamic** — each carries
> a confirmed date and a re-verify trigger (STEP F). Findings are sourced from
> current public authorities; **high-stakes rules require a qualified
> Saudi-licensed legal/DPO confirmation before production reliance** (STEP D).
> Uncertainty tiers per `THINKING.md`.

---

## STEP A — Governing authorities (jurisdiction × domain)

| # | Authority | Governs | Tier |
|---|---|---|---|
| A1 | **SDAIA** (Saudi Data & AI Authority) | PDPL + Implementing Regs + Data Transfer Reg; AI Ethics Principles & GenAI Guidelines; oversees NDMO | [Established] |
| A2 | **NDMO** (National Data Management Office, under SDAIA) | National data classification & governance, retention | [Established] |
| A3 | **NCA** (National Cybersecurity Authority) | Essential Cybersecurity Controls (ECC-2:2024) — healthcare is an essential sector | [Established] |
| A4 | **MOH** (Ministry of Health) + **NHIC** (Nat. Center for Health Information) | eHealth standards, Saudi Health Information Exchange policies, **NPHIES** platform | [Established] |
| A5 | **SFDA** (Saudi Food & Drug Authority) | Software-as-Medical-Device / digital health products | [Established] |
| A6 | **SCFHS** (Saudi Commission for Health Specialties) | Health-practitioner scope of practice | [Strong convergence] |
| A7 | **DGA / Nafath** (national digital identity, run under NIC) | Identity assurance / national SSO | [Established] |
| A8 | **CHI** (Council of Health Insurance) + **Saudi Health Council** | Health-data controls referenced by PDPL Implementing Regs | [Strong convergence] |

---

## STEP B/C — Current rules per compliance category

### Seed categories (regulatory-architecture §2)

| Cat | Rule (current) | Authority · instrument | Confirmed | Tier |
|---|---|---|---|---|
| **1 Data residency** | Sensitive/PII (incl. health) data should be **stored & processed inside KSA**; cross-border only with a lawful mechanism. Drives in-Kingdom hosting + in-Kingdom model inference. | A1 PDPL + Data Transfer Reg (reissued **1 Sep 2024**); A2 NDMO | 2026-06-06 | [Strong convergence] |
| **2 Consent & lawful basis** | Health data is **sensitive personal data**; requires **EXPLICIT consent** for consent-based processing; consent **freely given & separate per purpose**; sensitive data **barred from marketing**. | A1 PDPL + Implementing Regs | 2026-06-06 | [Established] |
| **3 Retention & deletion** | **Private providers: retain medical records 10 years** (longer for death cases); government / SHE-managed PHI: **indefinite**. Data-subject deletion/correction right exists **but the legal retention duty OVERRIDES deletion** of the medical record (PDPL recognizes overriding retention duty). | A4 MOH; A1 PDPL; A2 NDMO | 2026-06-06 | [Strong convergence] (secondary; confirm primary) |
| **4 Audit trail** | Every access/modification of patient data must be **logged in an audit trail**; tamper-evident; inspectable. | A4 MOH Saudi HIE Policies; A3 NCA ECC | 2026-06-06 | [Strong convergence] |
| **5 Identity assurance** | Strong identity verification before health-service actions; **Nafath** is the national, biometric, authoritative verifier (already used for Sehhaty appointment booking). | A7 Nafath/DGA; A4 MOH | 2026-06-06 | [Established] |
| **6 Breach / incident** | Notify **SDAIA within 72 hours** of *discovery* of a breach posing harm; notify affected individuals without undue delay. | A1 PDPL Implementing Regs **Art. 24** | 2026-06-06 | [Established] |
| **7 Cross-border transfer** | Default restricted; needs adequacy (no SDAIA list yet), SDAIA-approved SCCs, and a **risk assessment** for sensitive/large-scale transfers (Guideline **Feb 2025**). | A1 PDPL Data Transfer Reg + Risk Assessment Guideline | 2026-06-06 | [Strong convergence] |

### Added categories (derived from the authorities — §2 is a floor, not a checklist)

| Cat | Rule (current) | Authority · instrument | Confirmed | Tier |
|---|---|---|---|---|
| **8 AI transparency & accountability** | Disclose AI use; ensure explainability, human accountability, reliability & safety, privacy. (Guidelines non-binding but authoritative.) | A1 SDAIA AI Ethics Principles (2023) + GenAI Guidelines (**Jan 2024**) | 2026-06-06 | [Established] |
| **9 Non-medical scope boundary** | **Pure appointment scheduling is administrative — NOT a medical device** (SFDA). The agent must therefore **stay administrative**: no clinical advice, no triage, no decision that would make it SaMD or practice medicine. Clinically load-bearing reschedules → human. | A5 SFDA (MDS-G027 Digital Health; MDS-G23 SaMD); A6 SCFHS | 2026-06-06 | [Strong convergence] |
| **10 Cybersecurity baseline** | ECC-2:2024 — 114 controls / 5 domains: **MFA** for remote access, **encryption in transit & at rest**, patch mgmt, third-party/cloud controls. Infra/deployment layer. | A3 NCA ECC-2:2024 | 2026-06-06 | [Established] |

---

## STEP D — OPEN items (flagged, gated, NOT guessed)

| ID | Open question | Why it matters | Gate until resolved | Tier |
|---|---|---|---|---|
| D1 | ~~Exact retention period~~ **RESOLVED:** private 10y / gov indefinite. Remaining: primary-source confirmation + appointment-transaction-log vs medical-record distinction | Sets deletion clock; retention overrides deletion | Retention seam default **10y configurable**; **no auto-deletion** of records under retention duty | [Strong convergence] |
| D2 | Whether a conversational reschedule agent must **register with SFDA/MOH** or undergo a specific approval | License risk | Do not claim approved; flag in roadmap | [Hypothesis] |
| D3 | **Nafath assurance level / API contract** for a 3rd-party (non-gov) health app (Nafath is biometric/MFA → high-assurance, IAL2/3-equiv; exact private-sector onboarding contract unconfirmed) | Identity seam strength | Identity seam fail-closed; real Nafath integration is dependency **(b)** | [Hypothesis] on contract |
| D4 | ~~Is NPHIES the appointment write-path?~~ **RESOLVED:** appointments live in **Mawid / Sehhaty (MOH)** or hospital HIS; **NPHIES = insurance/claims exchange, NOT appointments**. Remaining: which SoR per facility (MOH-Mawid vs private HIS) | Determines SoR adapter target | SoR adapter behind one interface; bind to Mawid/Sehhaty or HIS per deployment | [Established] |
| D5 | Conditions for **in-Kingdom LLM inference** vs. cross-border (residency cat 1/7 applied to model calls) | PHI in prompts | Cross-border seam **blocks** model egress until in-KSA inference confirmed | [Strong convergence] that it's restricted |

**STEP D discipline:** every D-item gates the action that depends on it; an admitted
unknown is safe, a confident guess about a binding rule is not (`RED_LINES.md`).
A Saudi-licensed DPO/legal review is a named prerequisite to production.

---

## STEP F — Re-verification cadence
- All rules: **re-verify every 90 days** (regulatory environment is actively
  evolving — PDPL enforcement ramping 2025–2026).
- Early re-check triggers: SDAIA publishes adequacy-country list; new Data Transfer
  Reg version; MOH eHealth standards update; ECC new version; SFDA digital-health
  guidance update.
- Next scheduled re-verify: **2026-09-04**.

## Sources (consulted 2026-06-06)
- SDAIA Laws & Regulations — https://sdaia.gov.sa/en/SDAIA/about/Pages/RegulationsAndPolicies.aspx
- PDPL transition / sensitive data — Morgan Lewis https://www.morganlewis.com/pubs/2024/09/saudi-arabia-personal-data-protection-law-transition-period-ends-september-14
- Data transfer / residency — Dentons https://www.dentons.com/en/insights/alerts/2025/may/15/saudi-arabias-framework-for-cross-border-data-transfers ; Trade.gov https://www.trade.gov/market-intelligence/saudi-arabia-ict-cross-border-data-transfer-rules-now-under-enforcement
- Breach 72h / Art.24 — Baker McKenzie https://connectontech.bakermckenzie.com/saudi-arabia-publishes-guidance-on-data-breach-notification/
- NCA ECC — https://nca.gov.sa/en/regulatory-documents/controls-list/ecc/
- NDMO classification — SDAIA https://sdaia.gov.sa/ndmo/Files/PoliciesEn.pdf
- MOH Saudi HIE Policies — https://www.moh.gov.sa/en/Ministry/ehealthstd (IS0303)
- NPHIES — https://portal.nphies.sa/ig/introduction.html
- SFDA digital health / SaMD — https://www.sfda.gov.sa/sites/default/files/2025-08/MDS-G027.pdf ; MDS-G23
- SDAIA AI Ethics / GenAI Guidelines — https://regulations.ai/regulations/RAI-SA-NA-PCAESXX-2023
- Nafath — https://sdaia.gov.sa/en/Services/ServicesGuidelines/SingleSignontoGovernmentPrivateServices.pdf
