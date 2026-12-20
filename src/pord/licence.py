"""Candidate licence eligibility. This records the stated licence. It is not legal advice."""

from __future__ import annotations

from typing import Any

RESTRICTED_MARKERS = (
    "research license",
    "research licence",
    "non-commercial",
    "noncommercial",
    "cc-by-nc",
    "cc by-nc",
    "cc by nc",
)
ALLOWED_MARKERS = (
    "apache",
    "mit",
    "bsd",
    "cc-by",
    "cc by",
    "cc0",
    "example rules",
    "local rules",
)


def licence_status(licence: str | None, commercial_use: str | None = None) -> str:
    if commercial_use in {"allowed", "restricted", "unknown"}:
        return commercial_use
    text = (licence or "").strip().lower()
    if not text:
        return "unknown"
    if any(marker in text for marker in RESTRICTED_MARKERS):
        return "restricted"
    if any(marker in text for marker in ALLOWED_MARKERS):
        return "allowed"
    return "unknown"


def check_licence(candidate: dict[str, Any], intended_use: str) -> dict[str, Any]:
    status = licence_status(candidate.get("licence"), candidate.get("commercial_use"))
    use = intended_use if intended_use in {"commercial", "research"} else "commercial"
    eligible = True
    reason = "Licence allows the stated use."
    if use == "commercial" and status == "restricted":
        eligible = False
        reason = "Licence restricts commercial use, so this candidate cannot be recommended for a commercial switch."
    elif use == "commercial" and status == "unknown":
        eligible = False
        reason = "Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch."
    elif use == "research" and status == "restricted":
        reason = "Licence restricts commercial use. A research comparison can still be scored."
    elif status == "unknown":
        reason = "Licence is missing or unclear."
    return {
        "licence": candidate.get("licence"),
        "status": status,
        "intended_use": use,
        "eligible": eligible,
        "reason": reason,
    }
