"""B10.8 — Doctor Tool API."""
from __future__ import annotations

from fastapi import APIRouter

from services.doctor import copy_env_example, repair_dirs, run_checks

router = APIRouter(prefix="/api/doctor", tags=["doctor"])


@router.get("/check")
def doctor_check():
    return run_checks()


@router.post("/repair/dirs")
def repair_directories():
    return repair_dirs()


@router.post("/repair/env")
def repair_env():
    return copy_env_example()


@router.post("/repair/all")
def repair_all():
    results = {
        "dirs": repair_dirs(),
        "env": copy_env_example(),
    }
    check = run_checks()
    results["check_after"] = {
        "passed": check["passed"],
        "failed_count": check["failed_count"],
        "status": check["status"],
    }
    return results
