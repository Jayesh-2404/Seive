"""Redact common secrets before an original is stored.

The redaction is best effort. It runs on the stored copy only; the model still
sees the tool output. The goal is to keep secrets out of `~/.sieve`, not to
make the agent's context safe.
"""
import re

REDACTED = "[REDACTED]"

_ASSIGNMENT = re.compile(
    r"(?i)\b(aws_secret_access_key|secret_access_key|password|passwd|pwd|"
    r"client_secret|api[_-]?key|apikey|access[_-]?token|refresh[_-]?token|"
    r"auth[_-]?token|private[_-]?key|token)\b"
    r"(\s*[:=]\s*)([\"']?)([^\s\"']{8,})(\3)"
)
_BEARER = re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)([A-Za-z0-9._~+/-]+=*)")
_URL_CREDS = re.compile(r"(?i)(https?://)([^/\s:@]+):([^/\s@]+)@")
_PRIVATE_KEY = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
    re.S,
)
_AWS_KEY = re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")
_GITHUB = re.compile(
    r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,})\b")
_OPENAI = re.compile(r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}\b")
_GOOGLE = re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")
_SLACK = re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")
_STRIPE = re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b")
_JWT = re.compile(
    r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")


def _mask_assignment(match: re.Match) -> str:
    quote = match.group(3)
    return match.group(1) + match.group(2) + quote + REDACTED + quote


def redact_text(text: str) -> str:
    """Return a copy with common secret shapes replaced."""
    text = _PRIVATE_KEY.sub("[REDACTED PRIVATE KEY]", text)
    text = _URL_CREDS.sub(r"\1[REDACTED]@", text)
    text = _BEARER.sub(r"\1[REDACTED]", text)
    text = _ASSIGNMENT.sub(_mask_assignment, text)
    text = _AWS_KEY.sub("[REDACTED AWS KEY]", text)
    text = _GITHUB.sub("[REDACTED GITHUB TOKEN]", text)
    text = _OPENAI.sub("[REDACTED API KEY]", text)
    text = _GOOGLE.sub("[REDACTED GOOGLE KEY]", text)
    text = _SLACK.sub("[REDACTED SLACK TOKEN]", text)
    text = _STRIPE.sub("[REDACTED STRIPE KEY]", text)
    text = _JWT.sub("[REDACTED JWT]", text)
    return text
