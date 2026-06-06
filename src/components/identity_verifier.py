"""CONCERN: establish & assert who the caller is, to a measured assurance level.

Compliance cat. 5 (identity assurance). The real far-end is NAFATH (biometric /
MFA national identity) — honesty trichotomy state (b): the INTERFACE is real and
fail-closed; the live Nafath integration is a named external dependency.

This stub stands in for Nafath: it consults an injected directory of already-
verified sessions. Unknown/absent session -> NONE, verified=False (FAIL-CLOSED).
Nothing here ever 'assumes' identity.
"""
from __future__ import annotations

from contracts import IdentityAssertion, AssuranceLevel


class IdentityVerifier:
    """Interface to the identity authority. Inject a directory of verified
    sessions; production replaces this with a Nafath client implementing the
    same `verify` signature."""

    def __init__(self, verified_sessions: dict[str, IdentityAssertion] | None = None):
        # session_credential -> IdentityAssertion (what Nafath would attest)
        self._sessions = dict(verified_sessions or {})

    def verify(self, credential: str) -> IdentityAssertion:
        """Map an opaque session credential to an attested identity.
        FAIL-CLOSED: anything not present is unverified NONE."""
        if not credential:
            return IdentityAssertion("", AssuranceLevel.NONE, False)
        return self._sessions.get(
            credential, IdentityAssertion("", AssuranceLevel.NONE, False)
        )
