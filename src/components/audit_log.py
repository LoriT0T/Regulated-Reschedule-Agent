"""CONCERN: an append-only, tamper-EVIDENT record of every access and mutation.

Compliance cat. 4 (audit trail) + cat. 10 (ECC). Each entry is hash-chained:
hash_n = sha256(hash_{n-1} + canonical(entry)). Any retro-edit breaks the chain,
which `verify()` detects. Honesty trichotomy (b): a real WORM/immutable sink is
the external dependency; the chain integrity logic is real and tested here.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict


GENESIS = "0" * 64


@dataclass(frozen=True)
class AuditEntry:
    seq: int
    action: str
    actor: str
    details: dict
    prev_hash: str
    entry_hash: str


def _digest(prev_hash: str, seq: int, action: str, actor: str, details: dict) -> str:
    payload = json.dumps(
        {"seq": seq, "action": action, "actor": actor, "details": details, "prev": prev_hash},
        sort_keys=True, separators=(",", ":"), default=str,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class AuditLog:
    def __init__(self):
        self._entries: list[AuditEntry] = []

    @property
    def head(self) -> str:
        return self._entries[-1].entry_hash if self._entries else GENESIS

    def append(self, action: str, actor: str, details: dict | None = None) -> AuditEntry:
        seq = len(self._entries)
        prev = self.head
        details = details or {}
        h = _digest(prev, seq, action, actor, details)
        e = AuditEntry(seq, action, actor, details, prev, h)
        self._entries.append(e)
        return e

    def entries(self) -> list[AuditEntry]:
        return list(self._entries)

    def verify(self) -> bool:
        """Recompute the whole chain; True iff untampered."""
        prev = GENESIS
        for i, e in enumerate(self._entries):
            if e.seq != i or e.prev_hash != prev:
                return False
            if _digest(prev, e.seq, e.action, e.actor, e.details) != e.entry_hash:
                return False
            prev = e.entry_hash
        return True
