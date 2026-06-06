# TOOL REGISTRY — project instances (schema: ~/Foundry/knowledge/tool-registry.md)

Keyed by **data source**. These seams are realized as adapters; far-ends are named
external dependencies (honesty trichotomy state in parentheses).

| Tool name | Data source | Trigger | Scope | Pattern | Status |
|---|---|---|---|---|---|
| `appointment_sor` | **Mawid/Sehhaty (MOH) or hospital HIS** appointment records | need to read/mutate a patient's appointment | project | `src/components/appointment_repository.py` (in-memory stand-in) | **planned (b)** — interface live, far-end not connected |
| `nafath_identity` | National digital identity (Nafath) | verify caller before mutation | project | `src/components/identity_verifier.py` (stub) | **planned (b)** |
| `ksa_inference` | In-Kingdom LLM endpoint for `intake` | NL understanding of patient text | project | `src/components/intake.py` (deterministic stand-in) | **planned (b)** |
| `audit_sink` | Immutable/WORM audit store | persist the hash-chained trail | project | `src/components/audit_log.py` (in-memory chain) | **planned (b)** |
| `sdaia_breach` | SDAIA breach-reporting channel | report incident within 72h | project | `src/components/escalation_exit.py` | **planned (b)** |

> NOTE: **NPHIES is NOT registered** — it is the insurance/claims exchange, not the
> appointment system of record (see COMPLIANCE.md D4). Do not bind `appointment_sor`
> to NPHIES.
