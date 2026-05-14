# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path


root = Path.cwd()
frontend_dist = root / "frontend" / "dist"
datas = []
if frontend_dist.exists():
    datas.append((str(frontend_dist), "frontend/dist"))
frontend_public = root / "frontend" / "public"
if frontend_public.exists():
    datas.append((str(frontend_public), "frontend/public"))
docs = root / "docs"
if docs.exists():
    datas.append((str(docs), "docs"))

hiddenimports = [
    "uvicorn",
    "uvicorn.logging",
    "uvicorn.loops",
    "uvicorn.loops.auto",
    "uvicorn.protocols",
    "uvicorn.protocols.http",
    "uvicorn.protocols.http.auto",
    "uvicorn.protocols.websockets",
    "uvicorn.protocols.websockets.auto",
    "uvicorn.lifespan",
    "uvicorn.lifespan.on",
    "backend.main",
]

try:
    import webview  # noqa: F401

    hiddenimports.append("webview")
except Exception:
    pass

a = Analysis(
    ["jarvis/desktop_app.py"],
    pathex=[str(root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="JARVIS",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
