from __future__ import annotations

import json
from typing import Any

import audit_log as audit
from fastapi import HTTPException

from services import usejarvis_runtime
from services.actions.common import MAX_READ_BYTES
from services.actions.filesystem import list_dir, read_file
from services import vault

READ_ONLY_TOOLS: dict[str, dict[str, Any]] = {
    "filesystem.list_dir": {
        "id": "filesystem.list_dir",
        "name": "Verzeichnis auflisten",
        "category": "filesystem",
        "description": "Listet Dateien und Ordner innerhalb erlaubter lokaler Pfade.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absoluter oder relativer Pfad"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500, "default": 80},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"items": {"type": "array"}, "count": {"type": "integer"}},
        },
    },
    "filesystem.read_text": {
        "id": "filesystem.read_text",
        "name": "Textdatei lesen",
        "category": "filesystem",
        "description": "Liest eine Textdatei innerhalb erlaubter lokaler Pfade.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "required": ["path"],
            "properties": {
                "path": {"type": "string", "description": "Dateipfad"},
                "max_bytes": {
                    "type": "integer",
                    "minimum": 1024,
                    "maximum": MAX_READ_BYTES,
                    "default": MAX_READ_BYTES,
                },
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"content": {"type": "string"}, "size": {"type": "integer"}},
        },
    },
    "diagnostics.run_check": {
        "id": "diagnostics.run_check",
        "name": "Diagnose ausfuehren",
        "category": "diagnostics",
        "description": "Fuehrt eine lokale Systemdiagnose aus und liefert pruefbare Check-Ergebnisse.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {
                "scope": {"type": "string", "enum": ["basic", "deep"], "default": "basic"}
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"checks": {"type": "array"}, "summary": {"type": "object"}},
        },
    },
    "desktop.list_windows": {
        "id": "desktop.list_windows",
        "name": "Fensterliste abrufen",
        "category": "desktop",
        "description": "Listet sichtbare Fenster mit Titel, PID und Prozessname. Nur lesend.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "minimum": 1, "maximum": 200, "default": 50},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"windows": {"type": "array"}, "count": {"type": "integer"}},
        },
    },
    "desktop.active_window": {
        "id": "desktop.active_window",
        "name": "Aktives Fenster abrufen",
        "category": "desktop",
        "description": "Gibt das aktuell im Vordergrund aktive Fenster zurueck. Nur lesend.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {
            "type": "object",
            "properties": {"window": {"type": "object"}},
        },
    },
    "desktop.screenshot_meta": {
        "id": "desktop.screenshot_meta",
        "name": "Bildschirmmetadaten abrufen",
        "category": "desktop",
        "description": "Liefert Bildschirmgroesse und Zeitstempel. Kein Screenshot-Inhalt.",
        "risk": "medium",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {
            "type": "object",
            "properties": {"meta": {"type": "object"}},
        },
    },
    "app.focus": {
        "id": "app.focus",
        "name": "App in Vordergrund bringen",
        "category": "app",
        "description": "Bringt ein Fenster mit passendem Titel in den Vordergrund.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "required": ["title"],
            "properties": {
                "title": {"type": "string", "description": "Teil des Fenstertitels"},
            },
        },
        "output_schema": {"type": "object"},
    },
    "media.play_pause": {
        "id": "media.play_pause",
        "name": "Medien Play/Pause",
        "category": "media",
        "description": "Sendet den Play/Pause-Medienkey an das aktive Medienprogramm.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
    "media.next": {
        "id": "media.next",
        "name": "Naechster Track",
        "category": "media",
        "description": "Sendet den Naechster-Track-Medienkey.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
    "media.prev": {
        "id": "media.prev",
        "name": "Vorheriger Track",
        "category": "media",
        "description": "Sendet den Vorheriger-Track-Medienkey.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
    "media.volume_up": {
        "id": "media.volume_up",
        "name": "Lautstaerke erhoehen",
        "category": "media",
        "description": "Erhoehe die Systemlautstaerke um N Schritte.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {"steps": {"type": "integer", "minimum": 1, "maximum": 20, "default": 2}},
        },
        "output_schema": {"type": "object"},
    },
    "media.volume_down": {
        "id": "media.volume_down",
        "name": "Lautstaerke senken",
        "category": "media",
        "description": "Senke die Systemlautstaerke um N Schritte.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {"steps": {"type": "integer", "minimum": 1, "maximum": 20, "default": 2}},
        },
        "output_schema": {"type": "object"},
    },
    "media.mute": {
        "id": "media.mute",
        "name": "Stummschalten",
        "category": "media",
        "description": "Schaltet den Ton stumm oder hebt Stummschaltung auf.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
    "media.now_playing": {
        "id": "media.now_playing",
        "name": "Aktuelles Medium",
        "category": "media",
        "description": "Liest den aktuell laufenden Track aus dem Spotify-Fenstertitel.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
    "spotify.search": {
        "id": "spotify.search",
        "name": "Spotify Suche",
        "category": "spotify",
        "description": "Sucht Tracks auf Spotify per Name/Artist. Benoetigt Spotify API.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "required": ["query"],
            "properties": {
                "query": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
            },
        },
        "output_schema": {"type": "object"},
    },
    "spotify.current": {
        "id": "spotify.current",
        "name": "Spotify aktueller Track",
        "category": "spotify",
        "description": "Gibt den aktuell in Spotify laufenden Track zurueck.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
    "spotify.play": {
        "id": "spotify.play",
        "name": "Spotify abspielen",
        "category": "spotify",
        "description": "Spielt einen Track per Name oder URI auf Spotify ab.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Songname oder Artist - Songname"},
                "uri": {"type": "string", "description": "Spotify URI (spotify:track:...)"},
            },
        },
        "output_schema": {"type": "object"},
    },
    "spotify.pause": {
        "id": "spotify.pause",
        "name": "Spotify pausieren",
        "category": "spotify",
        "description": "Pausiert die Spotify Wiedergabe.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
    "spotify.resume": {
        "id": "spotify.resume",
        "name": "Spotify fortsetzen",
        "category": "spotify",
        "description": "Setzt die Spotify Wiedergabe fort.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {"type": "object", "properties": {}},
        "output_schema": {"type": "object"},
    },
}

WRITE_TOOLS: dict[str, dict[str, Any]] = {
    "filesystem.write_text": {
        "id": "filesystem.write_text",
        "name": "Textdatei schreiben",
        "category": "filesystem",
        "description": "Bereitet das Schreiben einer UTF-8 Textdatei vor. Ausfuehrung erst nach Freigabe.",
        "risk": "high",
        "requires_approval": True,
        "input_schema": {
            "type": "object",
            "required": ["path", "content"],
            "properties": {
                "path": {"type": "string", "description": "Zieldatei innerhalb erlaubter Pfade"},
                "content": {"type": "string", "description": "Dateiinhalt"},
                "overwrite": {"type": "boolean", "default": False},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}, "size": {"type": "integer"}},
        },
    },
    "email.create_draft": {
        "id": "email.create_draft",
        "name": "E-Mail Entwurf vorbereiten",
        "category": "email",
        "description": "Bereitet einen E-Mail-Entwurf lokal vor. Es wird nichts gesendet.",
        "risk": "high",
        "requires_approval": True,
        "input_schema": {
            "type": "object",
            "required": ["to", "subject", "body"],
            "properties": {
                "to": {"type": "string"},
                "subject": {"type": "string"},
                "body": {"type": "string"},
                "cc": {"type": "string"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"draft": {"type": "object"}, "sent": {"type": "boolean"}},
        },
    },
    "calendar.create_draft": {
        "id": "calendar.create_draft",
        "name": "Kalenderentwurf vorbereiten",
        "category": "calendar",
        "description": "Bereitet einen Kalendertermin lokal vor. Es wird kein Termin erstellt.",
        "risk": "high",
        "requires_approval": True,
        "input_schema": {
            "type": "object",
            "required": ["title", "start", "end"],
            "properties": {
                "title": {"type": "string"},
                "start": {"type": "string"},
                "end": {"type": "string"},
                "notes": {"type": "string"},
                "location": {"type": "string"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"draft": {"type": "object"}, "created": {"type": "boolean"}},
        },
    },
    "desktop.click": {
        "id": "desktop.click",
        "name": "Desktop Klick vorbereiten",
        "category": "desktop",
        "description": "Bereitet einen sichtbaren Mausklick vor. Ausfuehrung erst nach Freigabe.",
        "risk": "high",
        "requires_approval": True,
        "input_schema": {
            "type": "object",
            "required": ["x", "y"],
            "properties": {
                "x": {"type": "integer", "minimum": 0},
                "y": {"type": "integer", "minimum": 0},
                "button": {"type": "string", "enum": ["left", "right"], "default": "left"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"x": {"type": "integer"}, "y": {"type": "integer"}, "button": {"type": "string"}},
        },
    },
    "desktop.type_text": {
        "id": "desktop.type_text",
        "name": "Desktop Text vorbereiten",
        "category": "desktop",
        "description": "Bereitet Tastatureingabe im aktiven Fenster vor. Ausfuehrung erst nach Freigabe.",
        "risk": "high",
        "requires_approval": True,
        "input_schema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string", "minLength": 1, "maxLength": 500}},
        },
        "output_schema": {
            "type": "object",
            "properties": {"chars": {"type": "integer"}},
        },
    },
    "app.start": {
        "id": "app.start",
        "name": "App starten",
        "category": "app",
        "description": "Startet eine lokale Anwendung per Pfad. Benoetigt Freigabe.",
        "risk": "medium",
        "requires_approval": True,
        "input_schema": {
            "type": "object",
            "required": ["path"],
            "properties": {
                "path": {"type": "string", "description": "Pfad zur .exe oder App-Name"},
                "args": {"type": "array", "items": {"type": "string"}, "default": []},
            },
        },
        "output_schema": {"type": "object"},
    },
    "app.stop": {
        "id": "app.stop",
        "name": "App beenden",
        "category": "app",
        "description": "Beendet einen laufenden Prozess per Name (z.B. spotify.exe). Benoetigt Freigabe.",
        "risk": "medium",
        "requires_approval": True,
        "input_schema": {
            "type": "object",
            "required": ["name"],
            "properties": {
                "name": {"type": "string", "description": "Prozessname (z.B. spotify.exe)"},
            },
        },
        "output_schema": {"type": "object"},
    },
}

ENGINE_TOOLS: dict[str, dict[str, Any]] = {**READ_ONLY_TOOLS, **WRITE_TOOLS}

TOOL_CALL_ENVELOPE: dict[str, Any] = {
    "type": "object",
    "required": ["tool", "args"],
    "properties": {
        "tool": {"type": "string"},
        "args": {"type": "object"},
        "reason": {"type": "string"},
        "risk": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
        "requires_approval": {"type": "boolean"},
    },
}

PROTECTED_PREFIXES = (
    "filesystem.",
    "diagnostics.",
    "knowledge.",
    "audit.",
    "shell.",
    "email.",
    "calendar.",
    "desktop.",
    "app.",
    "media.",
    "spotify.",
)


def registry_payload() -> dict[str, Any]:
    return {
        "tool_engine": "o5-approval",
        "tool_call_envelope": TOOL_CALL_ENVELOPE,
        "tools": [vault.decorate_tool(item) for item in ENGINE_TOOLS.values()],
    }


def knows_tool(tool_id: str) -> bool:
    return tool_id in ENGINE_TOOLS


def blocks_unknown_tool(tool_id: str) -> bool:
    return any(tool_id.startswith(prefix) for prefix in PROTECTED_PREFIXES)


def normalize_tool_id(body: dict[str, Any]) -> str:
    return str(
        body.get("tool") or body.get("tool_id") or body.get("id") or body.get("name") or ""
    ).strip()


def run(body: dict[str, Any]) -> dict[str, Any]:
    tool_id = normalize_tool_id(body)
    args = body.get("args") if isinstance(body.get("args"), dict) else {}
    reason = str(body.get("reason") or "").strip()
    if not tool_id:
        raise HTTPException(400, "tool fehlt")
    if tool_id not in ENGINE_TOOLS:
        if blocks_unknown_tool(tool_id):
            raise HTTPException(403, f"Tool '{tool_id}' ist nicht freigegeben.")
        raise HTTPException(404, f"Tool '{tool_id}' nicht gefunden")

    tool = ENGINE_TOOLS[tool_id]
    try:
        workspace_id = str(body.get("workspace_id") or args.get("workspace_id") or "").strip()
        vault.ensure_tool_allowed(tool_id, workspace_id or None)
    except PermissionError as exc:
        raise HTTPException(403, f"Workspace Zugriff verweigert: {exc}") from exc
    if tool.get("requires_approval"):
        return _prepare_approval(tool_id, args, reason, tool)

    _audit(f"tool_engine_start:{tool_id}", tool_id, tool["risk"], result=reason or "Tool gestartet")
    try:
        result = _execute(tool_id, args)
        error = not bool(result.get("ok", True)) if isinstance(result, dict) else False
        _audit(
            f"tool_engine_{'error' if error else 'success'}:{tool_id}",
            tool_id,
            tool["risk"],
            result=json.dumps(result, ensure_ascii=False)[:240],
            error=str(result.get("error")) if error and isinstance(result, dict) else None,
        )
        return {
            "ok": True,
            "tool_id": tool_id,
            "requires_confirmation": False,
            "requires_approval": False,
            "risk": tool["risk"],
            "result": result,
        }
    except HTTPException:
        _audit(f"tool_engine_error:{tool_id}", tool_id, tool["risk"], error="HTTPException")
        raise
    except Exception as exc:
        _audit(f"tool_engine_error:{tool_id}", tool_id, tool["risk"], error=str(exc))
        raise HTTPException(500, str(exc)) from exc


def _execute(tool_id: str, args: dict[str, Any]) -> dict[str, Any]:
    if tool_id == "filesystem.list_dir":
        return list_dir(args.get("path"), int(args.get("limit") or 80))
    if tool_id == "filesystem.read_text":
        return read_file(str(args.get("path") or ""), int(args.get("max_bytes") or MAX_READ_BYTES))
    if tool_id == "diagnostics.run_check":
        from services import system as system_service

        scope = str(args.get("scope") or "basic").lower()
        if scope == "deep":
            return system_service.api_diagnostic_deep()
        return system_service.api_diagnostic_center()
    if tool_id == "desktop.list_windows":
        from services import desktop_observe
        limit = int(args.get("limit") or 50)
        windows = desktop_observe.list_windows(limit=limit)
        return {"ok": True, "windows": windows, "count": len(windows)}
    if tool_id == "desktop.active_window":
        from services import desktop_observe
        window = desktop_observe.active_window()
        return {"ok": True, "window": window}
    if tool_id == "desktop.screenshot_meta":
        from services import desktop_observe
        meta = desktop_observe.screenshot_meta()
        return {"ok": True, "meta": meta}
    if tool_id == "app.focus":
        from services import app_control
        return app_control.focus_window(str(args.get("title") or ""))
    if tool_id == "media.play_pause":
        from services import media_control
        return media_control.play_pause()
    if tool_id == "media.next":
        from services import media_control
        return media_control.next_track()
    if tool_id == "media.prev":
        from services import media_control
        return media_control.prev_track()
    if tool_id == "media.volume_up":
        from services import media_control
        return media_control.volume_up(int(args.get("steps") or 2))
    if tool_id == "media.volume_down":
        from services import media_control
        return media_control.volume_down(int(args.get("steps") or 2))
    if tool_id == "media.mute":
        from services import media_control
        return media_control.mute()
    if tool_id == "media.now_playing":
        from services import media_control
        return media_control.now_playing()
    if tool_id == "spotify.search":
        from services import spotify_client
        return spotify_client.search_track(str(args.get("query") or ""), int(args.get("limit") or 5))
    if tool_id == "spotify.current":
        from services import spotify_client
        return spotify_client.get_current()
    if tool_id == "spotify.play":
        from services import spotify_client
        if args.get("uri"):
            return spotify_client.play_uri(str(args["uri"]))
        return spotify_client.play_by_query(str(args.get("query") or ""))
    if tool_id == "spotify.pause":
        from services import spotify_client
        return spotify_client.pause()
    if tool_id == "spotify.resume":
        from services import spotify_client
        return spotify_client.resume()
    raise HTTPException(404, f"Tool '{tool_id}' nicht gefunden")


def _prepare_approval(
    tool_id: str, args: dict[str, Any], reason: str, tool: dict[str, Any]
) -> dict[str, Any]:
    try:
        action_type, payload, summary = _action_for_tool(tool_id, args, reason)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    action = usejarvis_runtime.create_action_request(
        action_type=action_type,
        summary=summary,
        payload=payload,
        risk=str(tool["risk"]),
    )
    _audit(
        f"tool_engine_pending:{tool_id}",
        tool_id,
        str(tool["risk"]),
        result=str(action.get("id") or "pending"),
    )
    return {
        "ok": True,
        "tool_id": tool_id,
        "requires_confirmation": True,
        "requires_approval": True,
        "approval_required": True,
        "risk": tool["risk"],
        "action": action,
        "message": "Diese Aktion wurde vorbereitet und benoetigt eine Freigabe.",
    }


def _action_for_tool(
    tool_id: str, args: dict[str, Any], reason: str
) -> tuple[str, dict[str, Any], str]:
    if tool_id == "filesystem.write_text":
        payload = {
            "path": str(args.get("path") or ""),
            "content": str(args.get("content") or ""),
            "overwrite": bool(args.get("overwrite") or False),
        }
        return (
            "filesystem.write_text_file",
            payload,
            reason or f"Textdatei schreiben: {payload['path']}",
        )
    if tool_id == "email.create_draft":
        payload = {
            "to": str(args.get("to") or ""),
            "subject": str(args.get("subject") or ""),
            "body": str(args.get("body") or ""),
            "cc": str(args.get("cc") or ""),
        }
        return (
            "email.create_draft",
            payload,
            reason or f"E-Mail Entwurf vorbereiten: {payload['to']} · {payload['subject']}",
        )
    if tool_id == "calendar.create_draft":
        payload = {
            "title": str(args.get("title") or args.get("subject") or ""),
            "start": str(args.get("start") or ""),
            "end": str(args.get("end") or ""),
            "notes": str(args.get("notes") or args.get("body") or ""),
            "location": str(args.get("location") or ""),
        }
        return (
            "calendar.create_draft",
            payload,
            reason or f"Kalenderentwurf vorbereiten: {payload['title']} · {payload['start']}",
        )
    if tool_id == "desktop.click":
        from services import desktop_control

        x, y, button = desktop_control.validate_click(
            args.get("x"), args.get("y"), str(args.get("button") or "left")
        )
        payload = {"x": x, "y": y, "button": button}
        return (
            "desktop.click",
            payload,
            reason or f"Desktop-Klick vorbereiten: {button} bei {x}/{y}",
        )
    if tool_id == "desktop.type_text":
        from services import desktop_control

        text = desktop_control.validate_text(args.get("text"))
        payload = {"text": text}
        return (
            "desktop.type_text",
            payload,
            reason or f"Desktop-Text vorbereiten: {len(text)} Zeichen",
        )
    if tool_id == "app.start":
        payload = {
            "path": str(args.get("path") or ""),
            "args": list(args.get("args") or []),
        }
        return (
            "app.start",
            payload,
            reason or f"App starten: {payload['path']}",
        )
    if tool_id == "app.stop":
        payload = {"name": str(args.get("name") or "")}
        return (
            "app.stop",
            payload,
            reason or f"App beenden: {payload['name']}",
        )
    raise HTTPException(404, f"Tool '{tool_id}' nicht gefunden")


def _audit(
    action: str, tool_id: str, risk: str, result: str | None = None, error: str | None = None
) -> None:
    try:
        audit.log_action(
            action=action, agent="tools", tool=tool_id, risk_level=risk, result=result, error=error
        )
    except Exception:
        pass
