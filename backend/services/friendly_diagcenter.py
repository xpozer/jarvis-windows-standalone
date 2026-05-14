from __future__ import annotations

from typing import Any

import audit_log as audit
from services import system as system_service

SEVERITY_ORDER = {"ok": 0, "info": 1, "warning": 2, "action_needed": 3, "critical": 4}


def severity_for_check(check: dict[str, Any]) -> str:
    if check.get("ok") is True:
        return "ok"
    name = str(check.get("name") or "").lower()
    error = str(check.get("error") or "").lower()
    combined = f"{name} {error}"
    if any(token in combined for token in ["port", "backend", "health", "startup"]):
        return "critical"
    if any(token in combined for token in ["dependencies", "python", "node", "ollama", "runtime"]):
        return "action_needed"
    return "warning"


def risk_for_severity(severity: str) -> str:
    if severity in {"critical", "action_needed"}:
        return "medium"
    if severity == "warning":
        return "low"
    return "low"


def plain_title(check: dict[str, Any]) -> str:
    name = str(check.get("name") or "System check").strip() or "System check"
    if check.get("ok") is True:
        return f"{name} looks fine"
    return f"{name} needs attention"


def plain_explanation(check: dict[str, Any], severity: str) -> str:
    name = str(check.get("name") or "this part")
    if check.get("ok") is True:
        return f"JARVIS checked {name} and did not find a visible problem."
    error = str(check.get("error") or "").strip()
    if severity == "critical":
        return f"JARVIS found a problem in {name} that can stop core features from working."
    if severity == "action_needed":
        return f"JARVIS found something in {name} that probably needs setup or repair before the feature works reliably."
    if error:
        return f"JARVIS found a warning in {name}: {error}"
    return f"JARVIS found a warning in {name}. The feature may still work, but it should be checked."


def next_steps_for_check(check: dict[str, Any], severity: str) -> list[str]:
    name = str(check.get("name") or "").lower()
    if check.get("ok") is True:
        return ["No action needed right now."]
    if "port" in name:
        return [
            "Close any other app that may use the same port.",
            "Restart JARVIS from the normal start script.",
            "Run the repair or self check tool if the problem stays.",
        ]
    if "dependencies" in name:
        return [
            "Run FIRST_SETUP again to install missing dependencies.",
            "Check whether Python and Node are available on this PC.",
            "Restart JARVIS after setup finishes.",
        ]
    if "backend" in name or "health" in name:
        return [
            "Restart the backend.",
            "Open the diagnostic package if the backend still does not respond.",
            "Check the latest backend log for the first visible error.",
        ]
    if "runtime" in name:
        return [
            "Restart JARVIS.",
            "Check whether local runtime files are readable.",
            "Run diagnostics again after restart.",
        ]
    return [
        "Refresh diagnostics once.",
        "Restart JARVIS if the warning stays.",
        "Open the technical details only if the normal steps do not help.",
    ]


def repair_hint_for_check(check: dict[str, Any], severity: str) -> dict[str, Any]:
    if check.get("ok") is True:
        return {
            "available": False,
            "risk_level": "low",
            "label": "No repair needed",
            "description": "This check is already healthy.",
        }
    name = str(check.get("name") or "").lower()
    if "dependencies" in name:
        return {
            "available": True,
            "risk_level": "medium",
            "label": "Run setup repair",
            "description": "Re-run setup to restore missing Python, Node or package dependencies.",
        }
    if "port" in name:
        return {
            "available": True,
            "risk_level": "medium",
            "label": "Restart backend services",
            "description": "Restart JARVIS services so ports can be released and rebound.",
        }
    return {
        "available": True,
        "risk_level": risk_for_severity(severity),
        "label": "Run diagnostics again",
        "description": "Repeat the check after a restart or repair step.",
    }


def friendly_item(check: dict[str, Any]) -> dict[str, Any]:
    severity = severity_for_check(check)
    return {
        "name": check.get("name") or "System check",
        "ok": bool(check.get("ok")),
        "severity": severity,
        "title": plain_title(check),
        "explanation": plain_explanation(check, severity),
        "next_steps": next_steps_for_check(check, severity),
        "repair_hint": repair_hint_for_check(check, severity),
        "technical": check,
    }


def overall_status(items: list[dict[str, Any]]) -> str:
    if not items:
        return "ok"
    worst = max(items, key=lambda item: SEVERITY_ORDER.get(item.get("severity") or "ok", 0))
    return str(worst.get("severity") or "ok")


def status_label(status: str) -> str:
    return {
        "ok": "Everything important looks fine.",
        "info": "JARVIS has information for you.",
        "warning": "JARVIS found something you should check.",
        "action_needed": "JARVIS needs a setup or repair step.",
        "critical": "A core feature may not work until this is fixed.",
    }.get(status, "JARVIS diagnostic status is unclear.")


def build_summary() -> dict[str, Any]:
    raw = system_service.api_diagnostic_center()
    checks = raw.get("checks") if isinstance(raw, dict) else []
    if not isinstance(checks, list):
        checks = []
    items = [friendly_item(check if isinstance(check, dict) else {"name": str(check), "ok": False}) for check in checks]
    status = overall_status(items)
    counts = {
        "total": len(items),
        "ok": len([item for item in items if item.get("severity") == "ok"]),
        "warning": len([item for item in items if item.get("severity") == "warning"]),
        "action_needed": len([item for item in items if item.get("severity") == "action_needed"]),
        "critical": len([item for item in items if item.get("severity") == "critical"]),
    }
    result = {
        "ok": status in {"ok", "info"},
        "status": status,
        "headline": status_label(status),
        "counts": counts,
        "items": items,
        "recommended_focus": [item for item in items if item.get("severity") != "ok"][:5],
        "technical_summary": raw.get("summary") if isinstance(raw, dict) else {},
    }
    try:
        audit.log_action(
            "FriendlyDiagCenterViewed",
            agent="diagnostic",
            tool="friendly_diagcenter",
            risk_level="low",
            result=status,
            meta=counts,
        )
    except Exception:
        pass
    return result
