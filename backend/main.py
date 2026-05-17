from __future__ import annotations

import asyncio
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import agent_registry
import audit_log as audit
import tool_registry

from config import (
    AGENT_STATUS_FILE,
    FRONTEND_ASSETS,
    FRONTEND_DIAG,
    FRONTEND_DIST,
    FRONTEND_INDEX,
    FRONTEND_PUBLIC,
)
from utils import log, read_json, write_json  # noqa: F401

from routes.agents import router as agents_router
from routes.approval_center import router as approval_center_router
from routes.audit import router as audit_router
from routes.backup import router as backup_router
from routes.calendar import router as calendar_router
from routes.chat import router as chat_router
from routes.credential_vault import router as credential_vault_router
from routes.day_start import router as day_start_router
from routes.desktop import router as desktop_router
from routes.diagnostic import router as diagnostic_router
from routes.dictation import router as dictation_router
from routes.document_chat import router as document_chat_router
from routes.email import router as email_router
from routes.entities import router as entities_router
from routes.export import router as export_router
from routes.files import router as files_router
from routes.first_run import router as first_run_router
from routes.knowledge import router as knowledge_router
from routes.lifeos import router as lifeos_router
from routes.local_chat import router as local_chat_router
from routes.memory import router as memory_router
from routes.metrics import router as metrics_router
from routes.notes_tasks import router as notes_tasks_router
from routes.open_loops import router as open_loops_router
from routes.operator import router as operator_router
from routes.plans import router as plans_router
from routes.proactive import router as proactive_router
from routes.realtime import router as realtime_router, telemetry_loop
from routes.remote import router as remote_router
from routes.research import router as research_router
from routes.research_capture import router as research_capture_router
from routes.runbooks import router as runbooks_router
from routes.skills import router as skills_router
from routes.system import router as system_router
from routes.tools import router as tools_router
from routes.tray import router as tray_router
from routes.updates import router as updates_router
from routes.usejarvis import router as usejarvis_router
from routes.vault import router as vault_router
from routes.voice import router as voice_router
from routes.windows import router as windows_router
from routes.work import router as work_router
from routes.workspaces import router as workspaces_router
from routes.app_control import router as app_control_router
from routes.spotify import router as spotify_router
from routes.permissions import router as permissions_router
from routes.emergency import router as emergency_router
from routes.providers import router as providers_router
from routes.mcp import router as mcp_router
from routes.doctor import router as doctor_router
from routes.wizard import router as wizard_router
from routes.mobile import router as mobile_router
from routes.mobile_push import router as mobile_push_router
from routes.computer_use import router as computer_use_router
from routes.marketplace import router as marketplace_router
from routes.search import router as search_router
from routes.contacts import router as contacts_router
from routes.capture import router as capture_router
from routes.focus import router as focus_router
from routes.briefing import router as briefing_router
from routes.daily_review import router as daily_review_router
from routes.user_profile import router as user_profile_router
from api.knowledge_graph import router as knowledge_graph_router

from services import _runtime as core
from services import usejarvis_runtime
from services import usejarvis_workflow

classify_agent = core.classify_agent
ollama_online = core.ollama_online

PROACTIVE_INTERVAL_S = 60


async def proactive_evaluation_loop():
    log("INFO", "proactive.loop_started", interval_s=PROACTIVE_INTERVAL_S)
    while True:
        try:
            await asyncio.sleep(PROACTIVE_INTERVAL_S)
            # Check quiet hours before evaluating
            from services.proactive_triggers import in_quiet_hours, read_state
            state = read_state()
            if not in_quiet_hours(state.get("settings", {})):
                from services.proactive_agent import evaluate_triggers
                loop = asyncio.get_running_loop()
                fired = await loop.run_in_executor(None, evaluate_triggers)
                if fired:
                    log("INFO", "proactive.auto_fired", count=len(fired))
        except asyncio.CancelledError:
            break
        except Exception as e:
            log("WARN", "proactive.loop_error", error=str(e))


@asynccontextmanager
async def lifespan(app: FastAPI):
    await on_startup()
    from services import realtime_bus

    realtime_bus.bind_loop(asyncio.get_running_loop())
    telemetry_task = asyncio.create_task(telemetry_loop())
    proactive_task = asyncio.create_task(proactive_evaluation_loop())
    try:
        yield
    finally:
        telemetry_task.cancel()
        proactive_task.cancel()
        try:
            await telemetry_task
        except (asyncio.CancelledError, Exception):
            pass
        try:
            await proactive_task
        except (asyncio.CancelledError, Exception):
            pass
        try:
            from services.mcp_stdio_client import shutdown_all as _mcp_stdio_shutdown
            _mcp_stdio_shutdown()
            log("INFO", "MCP stdio processes beendet")
        except Exception as exc:
            log("WARN", "MCP stdio shutdown fehler", error=str(exc))


app = FastAPI(title="JARVIS Windows Standalone API", version=core.app_version(), lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def on_startup():
    write_json(
        AGENT_STATUS_FILE,
        {
            "active": None,
            "phase": "idle",
            "last_agent": None,
            "updated_at": core.now_iso(),
            "note": "Backend neu gestartet",
        },
    )
    try:
        agent_registry.reset_all_status()
        agent_registry.init_registry()
        tool_registry.init_tools()
        log("INFO", "Agent Registry und Tool Registry initialisiert")
    except Exception as e:
        log("WARN", "Registry-Init fehlgeschlagen", error=str(e))
    try:
        usejarvis_runtime.init_runtime()
        usejarvis_workflow.init_workflow_runtime()
        usejarvis_runtime.audit(
            "system",
            "runtime.startup",
            "UseJARVIS Runtime und Workflow Runtime initialisiert",
            "low",
            {"version": core.app_version()},
        )
        log("INFO", "UseJARVIS Runtime und Workflow Runtime initialisiert")
    except Exception as e:
        log("WARN", "UseJARVIS Runtime Init fehlgeschlagen", error=str(e))
    try:
        audit.log_action("backend_startup", agent="system", result="ok")
    except Exception:
        pass
    try:
        from services import dictation_hotkey
        dictation_hotkey.start_runner()
        log("INFO", "Dictation Hotkey Runner aktiviert")
    except Exception as e:
        log("WARN", "Dictation Hotkey Runner konnte nicht aktiviert werden", error=str(e))
    try:
        from services import embeddings as _emb
        if _emb.check_model():
            log("INFO", "Semantische Suche aktiv (nomic-embed-text)")
        else:
            log("WARN", "nomic-embed-text fehlt — starte: ollama pull nomic-embed-text")
    except Exception as exc:
        log("WARN", "Embedding-Modell-Check fehlgeschlagen", error=str(exc))
    try:
        from services.proactive_agent import start_radar
        start_radar()
        log("INFO", "Open Loop Radar gestartet")
    except Exception as e:
        log("WARN", "Open Loop Radar konnte nicht gestartet werden", error=str(e))
    try:
        from services import mcp_registry as _mcp_reg
        _mcp_reg.sync_from_mcp_json()
        mcp_tools = _mcp_reg.get_all_mcp_tools()
        if mcp_tools:
            registered = tool_registry.register_mcp_tools(mcp_tools)
            log("INFO", f"MCP tools in ToolRegistry registriert", count=len(mcp_tools), new=registered)
    except Exception as exc:
        log("WARN", "MCP Tool Auto-Registrierung fehlgeschlagen", error=str(exc))
    log("INFO", "JARVIS Backend gestartet", version=core.app_version())


@app.middleware("http")
async def log_requests(req: Request, call_next):
    start = time.time()
    try:
        resp = await call_next(req)
        log(
            "INFO",
            "request",
            method=req.method,
            path=req.url.path,
            status=resp.status_code,
            ms=round((time.time() - start) * 1000),
        )
        return resp
    except Exception as e:
        log("ERROR", "request failed", method=req.method, path=req.url.path, error=str(e))
        raise


app.include_router(chat_router)
app.include_router(local_chat_router)
app.include_router(files_router)
app.include_router(research_router)
app.include_router(research_capture_router)
app.include_router(notes_tasks_router)
app.include_router(work_router)
app.include_router(windows_router)
app.include_router(voice_router)
app.include_router(dictation_router)
app.include_router(document_chat_router)
app.include_router(approval_center_router)
app.include_router(backup_router)
app.include_router(knowledge_router)
app.include_router(agents_router)
app.include_router(tools_router)
app.include_router(audit_router)
app.include_router(diagnostic_router)
app.include_router(skills_router)
app.include_router(system_router)
app.include_router(email_router)
app.include_router(export_router)
app.include_router(metrics_router)
app.include_router(realtime_router)
app.include_router(calendar_router)
app.include_router(day_start_router)
app.include_router(memory_router)
app.include_router(workspaces_router)
app.include_router(usejarvis_router)
app.include_router(updates_router)
app.include_router(lifeos_router)
app.include_router(tray_router)
app.include_router(plans_router)
app.include_router(proactive_router)
app.include_router(runbooks_router)
app.include_router(desktop_router)
app.include_router(remote_router)
app.include_router(open_loops_router)
app.include_router(vault_router)
app.include_router(credential_vault_router)
app.include_router(entities_router)
app.include_router(operator_router)
app.include_router(app_control_router)
app.include_router(spotify_router)
app.include_router(first_run_router)
app.include_router(permissions_router)
app.include_router(emergency_router)
app.include_router(providers_router)
app.include_router(mcp_router)
app.include_router(doctor_router)
app.include_router(wizard_router)
app.include_router(mobile_router)
app.include_router(mobile_push_router, prefix="/api")
app.include_router(computer_use_router)
app.include_router(marketplace_router)
app.include_router(search_router)
app.include_router(contacts_router)
app.include_router(capture_router)
app.include_router(focus_router)
app.include_router(briefing_router)
app.include_router(daily_review_router)
app.include_router(user_profile_router)
app.include_router(knowledge_graph_router)


@app.get("/", include_in_schema=False)
def root():
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)
    return {
        "name": "JARVIS Windows Standalone",
        "status": "online",
        "docs": "/docs",
        "health": "/health",
        "runtime": "/api/runtime/status",
        "workflows": "/api/runtime/workflows",
        "sidecars": "/api/runtime/sidecars",
        "credential_vault": "/credential-vault/status",
        "first_run": "/first-run/status",
        "first_run_wizard": "/first-run.html",
        "dictation": "/dictation/status",
        "dictate_page": "/dictate.html",
        "document_chat": "/document-chat/status",
        "documents_page": "/documents.html",
        "research_capture": "/research/status",
        "research_page": "/research.html",
        "approvals": "/approvals/status",
        "approvals_page": "/approvals.html",
        "memory_control": "/memory/control",
        "memory_page": "/memory.html",
        "friendly_diagnostics": "/diagnostics/friendly",
        "diagnostics_page": "/diagnostics.html",
        "hint": "Frontend Build fehlt. Bitte FIRST_SETUP.bat ausfuehren.",
    }


@app.get("/first-run.html", include_in_schema=False)
def frontend_first_run():
    candidate = FRONTEND_PUBLIC / "jarvis-first-run.html"
    if candidate.exists():
        return FileResponse(candidate)
    return {"status": "jarvis-first-run.html fehlt"}


@app.get("/dictate.html", include_in_schema=False)
def frontend_dictate():
    candidate = FRONTEND_PUBLIC / "jarvis-dictate.html"
    if candidate.exists():
        return FileResponse(candidate)
    return {"status": "jarvis-dictate.html fehlt"}


@app.get("/documents.html", include_in_schema=False)
def frontend_documents():
    candidate = FRONTEND_PUBLIC / "jarvis-documents.html"
    if candidate.exists():
        return FileResponse(candidate)
    return {"status": "jarvis-documents.html fehlt"}


@app.get("/research.html", include_in_schema=False)
def frontend_research():
    candidate = FRONTEND_PUBLIC / "jarvis-research.html"
    if candidate.exists():
        return FileResponse(candidate)
    return {"status": "jarvis-research.html fehlt"}


@app.get("/approvals.html", include_in_schema=False)
def frontend_approvals():
    candidate = FRONTEND_PUBLIC / "jarvis-approvals.html"
    if candidate.exists():
        return FileResponse(candidate)
    return {"status": "jarvis-approvals.html fehlt"}


@app.get("/memory.html", include_in_schema=False)
def frontend_memory_control():
    candidate = FRONTEND_PUBLIC / "jarvis-memory.html"
    if candidate.exists():
        return FileResponse(candidate)
    return {"status": "jarvis-memory.html fehlt"}


@app.get("/diagnostics.html", include_in_schema=False)
def frontend_friendly_diagnostics():
    candidate = FRONTEND_PUBLIC / "jarvis-diagnostics.html"
    if candidate.exists():
        return FileResponse(candidate)
    return {"status": "jarvis-diagnostics.html fehlt"}


@app.get("/diagnose.html", include_in_schema=False)
def frontend_diagnose():
    if FRONTEND_DIST.joinpath("diagnose.html").exists():
        return FileResponse(FRONTEND_DIST / "diagnose.html")
    if FRONTEND_DIAG.exists():
        return FileResponse(FRONTEND_DIAG)
    return {"status": "diagnose.html fehlt"}


if FRONTEND_ASSETS.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_ASSETS)), name="frontend-assets")


@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    if full_path.startswith((
        "api/", "v1/", "orchestrate/", "awareness/", "email/", "skills/", "debug/",
        "notes/", "tasks/", "reminders/", "system/", "windows/", "tools/", "actions/",
        "documents/", "web/", "work-agent/", "automation/", "briefing/", "folder-watch/",
        "backup/", "diagnostics/", "security/", "update/", "ui/", "knowledge/", "voice/",
        "dashboard", "app/", "health", "docs", "openapi.json", "agents/", "audit/",
        "diagnostic/", "work/", "deep/", "self-check", "export/", "plans/", "proactive/",
        "workspaces", "desktop/", "remote/", "open-loops/", "vault/", "entities/", "operator/",
        "credential-vault/", "first-run/", "first-run.html", "dictation/", "dictate.html",
        "document-chat/", "documents.html", "research/", "research.html", "approvals/", "approvals.html",
        "memory/", "memory.html", "diagnostics.html",
        "permissions/", "providers/", "mcp/",
        "doctor/", "wizard/", "mobile/", "computer/", "marketplace/", "contacts/", "capture/", "focus/",
        "profile/",
    )):
        raise HTTPException(404, "Not Found")
    candidate = FRONTEND_DIST / full_path
    if candidate.exists() and candidate.is_file():
        return FileResponse(candidate)
    public_candidate = FRONTEND_PUBLIC / full_path
    if public_candidate.exists() and public_candidate.is_file():
        return FileResponse(public_candidate)
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)
    return {
        "name": "JARVIS Windows Standalone",
        "status": "online",
        "missing": "frontend/dist/index.html",
    }
