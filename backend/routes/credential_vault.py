from __future__ import annotations

from fastapi import APIRouter, Request

from services import credential_vault

router = APIRouter(prefix="/credential-vault", tags=["credential-vault"])


@router.get("/status")
def api_credential_vault_status():
    return credential_vault.vault_status()


@router.get("")
def api_credential_vault():
    return credential_vault.vault_payload()


@router.get("/providers")
def api_credential_vault_providers():
    return credential_vault.provider_payload()


@router.get("/tools")
def api_credential_vault_tools():
    return credential_vault.tool_policy_payload()


@router.get("/workspaces")
def api_credential_vault_workspaces():
    return credential_vault.workspace_policy_payload()


@router.get("/environment")
def api_credential_vault_environment():
    return credential_vault.environment_hint()


@router.patch("/tools/{tool_id}")
async def api_credential_vault_set_tool_policy(tool_id: str, req: Request):
    body = await req.json()
    return credential_vault.set_tool_policy(tool_id=tool_id, patch=body)
