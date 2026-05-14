# PyInstaller spec for the JARVIS Desktop App wrapper.
# Build from repository root:
#   pyinstaller scripts/build/JARVIS_DESKTOP_APP.spec --clean --noconfirm

from pathlib import Path

block_cipher = None
root = Path.cwd()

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
    [str(root / "jarvis" / "desktop_app.py")],
    pathex=[str(root)],
    binaries=[],
    datas=[
        (str(root / "frontend" / "public"), "frontend/public"),
        (str(root / "docs"), "docs"),
    ],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tests", "node_modules", ".venv"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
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
