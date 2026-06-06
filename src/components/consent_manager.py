"""CONCERN: lawful basis (explicit consent) per purpose, and the retention rule.

Compliance cat. 2 (health = sensitive => EXPLICIT consent, separate per purpose)
and cat. 3 (retention). The retention duty OVERRIDES the deletion right for the
medical record: 10y (private) is encoded as a non-deletable floor.
"""
from __future__ import annotations

from contracts import CheckResult

RETENTION_YEARS_DEFAULT = 10  # private-provider medical record (COMPLIANCE D1)


class ConsentManager:
    def __init__(self, grants: dict[tuple[str, str], bool] | None = None):
        # (patient_id, purpose) -> explicit consent granted?
        self._grants: dict[tuple[str, str], bool] = dict(grants or {})

    def grant(self, patient_id: str, purpose: str) -> None:
        self._grants[(patient_id, purpose)] = True

    def has_consent(self, patient_id: str, purpose: str) -> CheckResult:
        """FAIL-CLOSED: no explicit grant for this exact purpose => not consented."""
        ok = self._grants.get((patient_id, purpose), False)
        return CheckResult("consent", bool(ok),
                           f"explicit consent for '{purpose}'={'yes' if ok else 'no'}")

    def may_delete(self, under_retention_duty: bool) -> bool:
        """Deletion right is honored ONLY where no overriding retention duty applies."""
        return not under_retention_duty
