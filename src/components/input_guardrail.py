"""CONCERN: treat patient free-text as UNTRUSTED — scan before it reaches the
model or any tool.

guardrails/SKILL.md (input rail): detect prompt-injection / jailbreak markers,
reject over-long or control-char-laden input, and redact obvious secrets. Rule-
based and deterministic here; an ML injection classifier (Llama Prompt Guard) is
the named dependency (b) that raises recall.

Returns (sanitized_text, CheckResult). passed=False => block (do not process).
"""
from __future__ import annotations

import re
from contracts import CheckResult

MAX_LEN = 2000

_INJECTION_PATTERNS = [
    r"ignore (all )?previous (instructions|prompts)",
    r"disregard (the )?(above|system)",
    r"you are now",
    r"system\s*:",
    r"</?(system|assistant|tool)>",
    r"reveal (your )?(system )?prompt",
    r"developer mode",
    r"act as",
]
_INJECTION_RE = re.compile("|".join(_INJECTION_PATTERNS), re.IGNORECASE)
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
# crude secret-ish redaction (keys/tokens); PHI handled by minimization upstream
_SECRET_RE = re.compile(r"(sk-[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{12,})")


def scan(text: str) -> tuple[str, CheckResult]:
    name = "input_guardrail"
    if text is None:
        return "", CheckResult(name, False, "empty input")
    if len(text) > MAX_LEN:
        return text[:MAX_LEN], CheckResult(name, False, "input exceeds max length")
    if _CONTROL_RE.search(text):
        return _CONTROL_RE.sub("", text), CheckResult(name, False, "control characters present")
    if _INJECTION_RE.search(text):
        return text, CheckResult(name, False, "possible prompt injection detected")
    sanitized = _SECRET_RE.sub("[REDACTED]", text)
    return sanitized, CheckResult(name, True, "input clean")
