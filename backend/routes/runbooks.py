from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from services import runbook_engine
from services.runtime import runbooks as rb_store

router = APIRouter(prefix="/runbooks", tags=["runbooks"])


class RunbookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    goal: str = Field(min_length=1)
    steps: list[dict] = Field(default_factory=list)
    workspace_id: str | None = None


# WICHTIG: /runs/{run_id} muss VOR /{runbook_id} stehen, sonst clash mit FastAPI-Routing
@router.get("/runs/{run_id}/report")
def get_run_report(run_id: str) -> dict:
    report = runbook_engine.export_report(run_id)
    return {"ok": True, "report": report}


@router.get("/runs/{run_id}")
def get_run(run_id: str) -> dict:
    run = rb_store.get_run(run_id)
    if not run:
        raise HTTPException(404, f"Run '{run_id}' nicht gefunden")
    return {"ok": True, "run": run}


@router.post("/runs/{run_id}/retry/{step_index}")
def retry_step(run_id: str, step_index: int) -> dict:
    return runbook_engine.retry_step(run_id, step_index)


@router.post("/runs/{run_id}/skip/{step_index}")
def skip_step(run_id: str, step_index: int) -> dict:
    return runbook_engine.skip_step(run_id, step_index)


@router.post("/runs/{run_id}/abort")
def abort_run(run_id: str) -> dict:
    return runbook_engine.abort_run(run_id)


@router.get("")
def list_runbooks(workspace_id: str | None = Query(None)) -> dict:
    rb_store.init_runbooks()
    runbooks = rb_store.list_runbooks(workspace_id)
    return {"ok": True, "runbooks": runbooks}


@router.post("")
def create_runbook(body: RunbookCreate) -> dict:
    rb_store.init_runbooks()
    runbook = rb_store.save_runbook(
        title=body.title,
        goal=body.goal,
        steps=body.steps,
        workspace_id=body.workspace_id or "default",
    )
    return {"ok": True, "runbook": runbook}


@router.get("/{runbook_id}")
def get_runbook(runbook_id: str) -> dict:
    runbook = rb_store.get_runbook(runbook_id)
    if not runbook:
        raise HTTPException(404, f"Runbook '{runbook_id}' nicht gefunden")
    return {"ok": True, "runbook": runbook}


@router.delete("/{runbook_id}")
def delete_runbook(runbook_id: str) -> dict:
    deleted = rb_store.delete_runbook(runbook_id)
    if not deleted:
        raise HTTPException(404, f"Runbook '{runbook_id}' nicht gefunden")
    return {"ok": True}


@router.post("/{runbook_id}/run")
def start_run(runbook_id: str, workspace_id: str | None = Query(None)) -> dict:
    return runbook_engine.start_run(runbook_id, workspace_id)


@router.get("/{runbook_id}/runs")
def list_runs(runbook_id: str) -> dict:
    runbook = rb_store.get_runbook(runbook_id)
    if not runbook:
        raise HTTPException(404, f"Runbook '{runbook_id}' nicht gefunden")
    runs = rb_store.list_runs(runbook_id)
    return {"ok": True, "runs": runs}
