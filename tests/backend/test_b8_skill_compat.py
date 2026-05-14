from __future__ import annotations


def example_manifest(**overrides):
    manifest = {
        "schema_version": "1.0",
        "name": "local-note-helper",
        "version": "0.1.0",
        "description": "Creates local note drafts from user supplied text.",
        "author": {"name": "JARVIS Test"},
        "license": "MIT",
        "permissions": [
            {
                "name": "filesystem",
                "scope": "workspace",
                "access": "read",
                "required": True,
                "reason": "Read local notes selected by the user.",
            }
        ],
        "inputs": [
            {"name": "text", "type": "string", "required": True, "description": "Draft text"}
        ],
        "outputs": [{"name": "draft", "type": "string", "description": "Generated draft"}],
        "examples": [
            {"title": "Draft note", "input": {"text": "hello"}, "output": {"draft": "hello"}}
        ],
        "tags": ["notes", "local"],
        "runtime": {"type": "python", "entrypoint": "handler.py"},
    }
    manifest.update(overrides)
    return manifest


def test_b8_valid_manifest_installs_with_low_risk(monkeypatch, tmp_path):
    from services import skill_compat

    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", tmp_path / "skill_compat.json")

    result = skill_compat.install_manifest(
        example_manifest(),
        source={"catalog": "local", "url": "file://local-note-helper", "checksum": "sha256:test"},
    )

    assert result["ok"] is True
    installed = result["skill"]
    assert installed["id"] == "local-note-helper@0.1.0"
    assert installed["status"] == "installed"
    assert installed["risk_level"] == "low"
    assert installed["source"]["checksum"] == "sha256:test"
    assert skill_compat.list_installed()["skills"][0]["id"] == "local-note-helper@0.1.0"


def test_b8_permission_mapper_escalates_write_and_network():
    from services import skill_compat

    manifest = example_manifest(
        permissions=[
            {
                "name": "filesystem",
                "scope": "workspace",
                "access": "write",
                "required": True,
                "reason": "Write generated files.",
            },
            {
                "name": "network",
                "scope": "internet",
                "access": "read",
                "required": False,
                "reason": "Fetch public metadata.",
            },
        ]
    )

    validated = skill_compat.validate_manifest(manifest)

    assert skill_compat.risk_for_manifest(validated) == "high"
    mapped = skill_compat.map_permissions(validated.permissions)
    assert mapped[0]["risk_level"] == "medium"
    assert mapped[1]["risk_level"] == "high"


def test_b8_invalid_manifest_reports_stable_error():
    from services import skill_compat

    result = skill_compat.validate_manifest_result({"name": "Bad Name"})

    assert result["ok"] is False
    assert result["error"]["code"] == "invalid_manifest"
    assert any(item["field"] == "schema_version" for item in result["error"]["issues"])


def test_b8_skill_compat_api_status_schema_install_and_list(client, monkeypatch, tmp_path):
    from services import skill_compat

    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", tmp_path / "skill_compat.json")

    status = client.get("/skills/compat/status")
    assert status.status_code == 200
    assert status.json()["ok"] is True
    assert status.json()["schema_version"] == "1.0"

    schema = client.get("/skills/compat/schema")
    assert schema.status_code == 200
    assert schema.json()["schema"]["title"] == "JARVIS agentskills.io-compatible skill manifest"

    installed = client.post(
        "/skills/compat/install",
        json={
            "manifest": example_manifest(),
            "source": {
                "catalog": "local",
                "url": "file://local-note-helper",
                "checksum": "sha256:test",
            },
        },
    )
    assert installed.status_code == 200
    assert installed.json()["skill"]["id"] == "local-note-helper@0.1.0"

    listed = client.get("/skills/compat/installed")
    assert listed.status_code == 200
    assert listed.json()["count"] == 1


def test_b8_skill_compat_health_check_reports_malformed_installed_manifest(monkeypatch, tmp_path):
    from services import skill_compat

    registry_file = tmp_path / "skill_compat.json"
    registry_file.write_text(
        '[{"id": "bad-skill@0.1.0", "status": "installed", "manifest": {"name": "Bad Name"}}]',
        encoding="utf-8",
    )
    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", registry_file)

    result = skill_compat.registry_health_check()

    assert result["ok"] is False
    assert result["status"] == "attention"
    assert result["installed_count"] == 1
    assert result["malformed_count"] == 1
    assert result["issues"][0]["id"] == "bad-skill@0.1.0"
    assert result["issues"][0]["code"] == "invalid_manifest"


def test_b8_diagcenter_includes_skillcompat_manifest_health(client, monkeypatch, tmp_path):
    from services import skill_compat

    registry_file = tmp_path / "skill_compat.json"
    registry_file.write_text(
        '[{"id": "bad-skill@0.1.0", "status": "installed", "manifest": {"name": "Bad Name"}}]',
        encoding="utf-8",
    )
    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", registry_file)

    response = client.get("/diagnostic/center")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is False
    skill_check = next(item for item in data["checks"] if item["name"] == "SkillCompat Manifests")
    assert skill_check["ok"] is False
    assert skill_check["error"] == "1 malformed installed skill manifest"
    assert data["sections"]["skill_compat"]["issues"][0]["code"] == "invalid_manifest"


def test_b8_skill_execution_runs_python_entrypoint_in_sandbox(monkeypatch, tmp_path):
    import audit_log
    from services import skill_compat

    registry_file = tmp_path / "skill_compat.json"
    skill_dir = tmp_path / "skills" / "local-note-helper"
    skill_dir.mkdir(parents=True)
    (skill_dir / "handler.py").write_text(
        "import json, sys\n"
        "payload = json.load(sys.stdin)\n"
        "print(json.dumps({'draft': payload['text'].upper()}))\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", registry_file)
    monkeypatch.setattr(audit_log, "AUDIT_FILE", tmp_path / "audit_log.json")

    skill_compat.install_manifest(
        example_manifest(runtime={"type": "python", "entrypoint": "handler.py"}),
        installed_path=str(skill_dir),
    )

    result = skill_compat.execute_skill("local-note-helper@0.1.0", {"text": "hello"})

    assert result["ok"] is True
    assert result["status"] == "executed"
    assert result["stdout_json"]["draft"] == "HELLO"
    assert result["sandbox"]["network"] is False
    audit_entries = audit_log.get_entries(agent="skill_compat")
    assert audit_entries[0]["action"] == "SkillExecuted"


def test_b8_skill_execution_enforces_timeout(monkeypatch, tmp_path):
    from services import skill_compat

    registry_file = tmp_path / "skill_compat.json"
    skill_dir = tmp_path / "skills" / "slow-helper"
    skill_dir.mkdir(parents=True)
    (skill_dir / "handler.py").write_text("import time\ntime.sleep(3)\n", encoding="utf-8")
    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", registry_file)

    skill_compat.install_manifest(
        example_manifest(
            name="slow-helper",
            runtime={"type": "python", "entrypoint": "handler.py", "timeout_seconds": 1},
        ),
        installed_path=str(skill_dir),
    )

    result = skill_compat.execute_skill("slow-helper@0.1.0", {})

    assert result["ok"] is False
    assert result["status"] == "failed"
    assert result["error"]["code"] == "timeout"


def test_b8_skill_execution_rejects_denied_path(monkeypatch, tmp_path):
    from services import skill_compat

    registry_file = tmp_path / "skill_compat.json"
    skill_dir = tmp_path / "skills" / "path-helper"
    allowed_dir = tmp_path / "allowed"
    skill_dir.mkdir(parents=True)
    allowed_dir.mkdir()
    (skill_dir / "handler.py").write_text("print('should not run')\n", encoding="utf-8")
    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", registry_file)

    skill_compat.install_manifest(
        example_manifest(
            name="path-helper",
            runtime={
                "type": "python",
                "entrypoint": "handler.py",
                "allowed_paths": [str(allowed_dir)],
            },
        ),
        installed_path=str(skill_dir),
    )

    result = skill_compat.execute_skill("path-helper@0.1.0", {})

    assert result["ok"] is False
    assert result["status"] == "blocked"
    assert result["error"]["code"] == "denied_path"


def test_b8_skill_execution_requires_approval_for_medium_risk(monkeypatch, tmp_path):
    from services import approval_center, skill_compat

    monkeypatch.setattr(skill_compat, "SKILL_COMPAT_REGISTRY_FILE", tmp_path / "skill_compat.json")
    monkeypatch.setattr(approval_center, "APPROVALS_FILE", tmp_path / "approvals.json")
    skill_dir = tmp_path / "skills" / "write-helper"
    skill_dir.mkdir(parents=True)
    (skill_dir / "handler.py").write_text("print('should wait')\n", encoding="utf-8")

    manifest = example_manifest(
        name="write-helper",
        permissions=[
            {
                "name": "filesystem",
                "scope": "workspace",
                "access": "write",
                "required": True,
                "reason": "Write generated files.",
            }
        ],
    )
    skill_compat.install_manifest(manifest, installed_path=str(skill_dir))

    result = skill_compat.execute_skill("write-helper@0.1.0", {"text": "hello"})

    assert result["ok"] is True
    assert result["status"] == "pending_approval"
    assert result["approval_required"] is True
    assert result["approval"]["risk_level"] == "medium"
    assert approval_center.list_approvals(status="pending")["count"] == 1
