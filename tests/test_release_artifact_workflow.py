from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_installer_build_scripts_documented_by_release_docs_exist() -> None:
    assert (ROOT / "scripts/build/JARVIS_DESKTOP_APP.spec").is_file()
    assert (ROOT / "scripts/build/BUILD_JARVIS_INSTALLER.ps1").is_file()
    assert (ROOT / "scripts/build/SIGN_JARVIS_ARTIFACT.ps1").is_file()


def test_release_workflow_publishes_zip_and_installer_artifacts() -> None:
    workflow = read(".github/workflows/release.yml")

    assert "scripts\\maintenance\\build-release-zip.ps1" in workflow
    assert "scripts\\build\\BUILD_JARVIS_INSTALLER.ps1" in workflow
    assert "release/*.zip" in workflow
    assert "release/*.sha256.txt" in workflow
    assert "release/JARVIS-Setup-*.exe" in workflow
