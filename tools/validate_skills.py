from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

HIGH_RISK_PERMISSIONS = {"shell", "network:http_post", "email:send", "sap:write", "desktop:click", "desktop:type"}
MEDIUM_RISK_PERMISSIONS = {"write:file", "write:clipboard", "network:http_get", "email:draft", "calendar:draft", "sap:draft_text"}


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: manifest must be a YAML object")
    return data


def validate_risk_mapping(path: Path, data: dict) -> None:
    risk = data.get("risk_level")
    permissions = data.get("permissions") or []
    names = {str(item.get("name")) for item in permissions if isinstance(item, dict)}
    if names & HIGH_RISK_PERMISSIONS and risk != "high":
        raise ValueError(f"{path}: high-risk permission requires risk_level: high")
    if names & MEDIUM_RISK_PERMISSIONS and risk == "low":
        raise ValueError(f"{path}: medium-risk permission cannot use risk_level: low")


def validate_manifest(path: Path, schema: dict) -> None:
    data = load_yaml(path)
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda err: list(err.path))
    if errors:
        rendered = "; ".join(f"{'.'.join(map(str, err.path)) or '<root>'}: {err.message}" for err in errors)
        raise ValueError(f"{path}: schema validation failed: {rendered}")
    validate_risk_mapping(path, data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate agentskills.io-compatible JARVIS skill manifests.")
    parser.add_argument("--root", required=True, help="Directory containing community skill manifests.")
    parser.add_argument("--schema", required=True, help="JSON schema path.")
    args = parser.parse_args()

    root = Path(args.root)
    schema_path = Path(args.schema)
    if not root.exists():
        print(f"Skill root does not exist yet: {root}")
        return 0
    schema = load_yaml(schema_path)
    files = sorted([*root.rglob("*.yml"), *root.rglob("*.yaml")])
    if not files:
        print(f"No skill manifests found under {root}")
        return 0
    failed = False
    for path in files:
        try:
            validate_manifest(path, schema)
            print(f"OK {path}")
        except Exception as exc:  # noqa: BLE001
            failed = True
            print(f"ERROR {exc}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
