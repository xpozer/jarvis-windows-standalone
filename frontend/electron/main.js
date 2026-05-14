"use strict";

const {
  app, BrowserWindow, Tray, Menu, ipcMain,
  nativeImage, dialog, shell, session,
} = require("electron");
const { spawn } = require("child_process");
const path = require("path");
const http = require("http");
const fs = require("fs");

// ── Path helpers ──────────────────────────────────────────────────────────────

const IS_PACKAGED = app.isPackaged;

// Install dir = folder that contains JARVIS.exe
const INSTALL_DIR = IS_PACKAGED
  ? path.dirname(app.getPath("exe"))
  : path.resolve(__dirname, "../..");

// Backend source (in packaged app: resources/backend)
const BACKEND_DIR = IS_PACKAGED
  ? path.join(process.resourcesPath, "backend")
  : path.resolve(__dirname, "../../backend");

// Frontend dist (loaded directly by Electron)
const FRONTEND_DIST = IS_PACKAGED
  ? path.join(__dirname, "..", "dist", "index.html")
  : null; // dev uses Vite dev server

// Venv python
const VENV_PYTHON = path.join(
  INSTALL_DIR,
  ".venv",
  process.platform === "win32" ? "Scripts\\python.exe" : "bin/python"
);

const BACKEND_PORT = 8000;
const BACKEND_URL  = `http://127.0.0.1:${BACKEND_PORT}`;
const HEALTH_URL   = `${BACKEND_URL}/health`;

// ── State ─────────────────────────────────────────────────────────────────────

let mainWindow   = null;
let splashWindow = null;
let tray         = null;
let backendProc  = null;
let backendReady = false;
app.isQuitting   = false;

// ── Find Python ───────────────────────────────────────────────────────────────

function findPython() {
  // 1. Venv (preferred — set up by installer)
  if (fs.existsSync(VENV_PYTHON)) return VENV_PYTHON;

  // 2. User-local Python installs
  const localAppData = process.env.LOCALAPPDATA || "";
  const versions = ["Python313","Python312","Python311","Python310"];
  for (const v of versions) {
    const p = path.join(localAppData, "Programs", "Python", v, "python.exe");
    if (fs.existsSync(p)) return p;
  }

  // 3. System Python
  const sysVersions = ["3.13","3.12","3.11","3.10"];
  for (const v of sysVersions) {
    const p = path.join("C:\\Python" + v.replace(".",""), "python.exe");
    if (fs.existsSync(p)) return p;
  }

  // 4. Fallback: hope it's in PATH
  return "python";
}

// ── Backend lifecycle ─────────────────────────────────────────────────────────

function startBackend() {
  const python = findPython();
  const env = {
    ...process.env,
    JARVIS_ELECTRON: "1",
    JARVIS_DATA_DIR: path.join(INSTALL_DIR, "data"),
    PYTHONUNBUFFERED: "1",
  };

  backendProc = spawn(
    python,
    ["-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", String(BACKEND_PORT), "--no-access-log"],
    { cwd: BACKEND_DIR, env, windowsHide: true }
  );

  backendProc.stdout?.on("data", (d) => console.log("[backend]", d.toString().trim()));
  backendProc.stderr?.on("data", (d) => console.error("[backend]", d.toString().trim()));
  backendProc.on("exit", (code) => {
    console.log("[backend] exited with code", code);
    if (!app.isQuitting && code !== 0) showBackendError();
  });
}

function stopBackend() {
  if (!backendProc) return;
  try {
    if (process.platform === "win32") {
      spawn("taskkill", ["/pid", String(backendProc.pid), "/f", "/t"]);
    } else {
      backendProc.kill("SIGTERM");
    }
  } catch (_) {}
  backendProc = null;
}

// ── Health check ──────────────────────────────────────────────────────────────

function pollHealth(resolve, reject, deadline) {
  if (Date.now() > deadline) { reject(new Error("Backend timeout")); return; }
  http.get(HEALTH_URL, (res) => {
    if (res.statusCode >= 200 && res.statusCode < 500) resolve();
    else setTimeout(() => pollHealth(resolve, reject, deadline), 600);
    res.resume();
  }).on("error", () => setTimeout(() => pollHealth(resolve, reject, deadline), 600));
}

function waitForBackend(timeoutMs = 45000) {
  return new Promise((resolve, reject) => {
    pollHealth(resolve, reject, Date.now() + timeoutMs);
  });
}

// ── Splash window ─────────────────────────────────────────────────────────────

function createSplash() {
  splashWindow = new BrowserWindow({
    width: 480, height: 320,
    frame: false, transparent: false,
    resizable: false, alwaysOnTop: true,
    center: true, show: false,
    backgroundColor: "#050508",
    webPreferences: { nodeIntegration: false, contextIsolation: true },
  });
  splashWindow.loadFile(path.join(__dirname, "splash.html"));
  splashWindow.once("ready-to-show", () => splashWindow.show());
}

function setSplashStatus(msg) {
  if (!splashWindow || splashWindow.isDestroyed()) return;
  splashWindow.webContents.executeJavaScript(
    `document.getElementById('status') && (document.getElementById('status').textContent = ${JSON.stringify(msg)})`
  ).catch(() => {});
}

// ── Main window ───────────────────────────────────────────────────────────────

function createMainWindow() {
  const { screen } = require("electron");
  const { width, height } = screen.getPrimaryDisplay().workAreaSize;

  mainWindow = new BrowserWindow({
    width: Math.min(1440, width - 80),
    height: Math.min(960, height - 60),
    minWidth: 900, minHeight: 600,
    frame: false, titleBarStyle: "hidden",
    backgroundColor: "#050508",
    show: false, center: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: true,
    },
  });

  // Inject Origin header so CORS allowlist matches
  session.defaultSession.webRequest.onBeforeSendHeaders(
    { urls: [`http://127.0.0.1:${BACKEND_PORT}/*`] },
    (details, callback) => {
      details.requestHeaders["Origin"] = "http://localhost:5173";
      callback({ requestHeaders: details.requestHeaders });
    }
  );

  // Load: packaged → local dist file; dev → Vite dev server
  if (IS_PACKAGED && FRONTEND_DIST) {
    mainWindow.loadFile(FRONTEND_DIST);
  } else {
    mainWindow.loadURL("http://localhost:5173");
  }

  mainWindow.once("ready-to-show", () => {
    if (splashWindow && !splashWindow.isDestroyed()) {
      splashWindow.destroy();
      splashWindow = null;
    }
    mainWindow.show();
    mainWindow.focus();
    tray?.setToolTip("JARVIS — Bereit");
  });

  mainWindow.on("close", (e) => {
    if (!app.isQuitting) {
      e.preventDefault();
      mainWindow.hide();
    }
  });

  mainWindow.on("closed", () => { mainWindow = null; });
}

// ── Error handling ────────────────────────────────────────────────────────────

function showBackendError() {
  if (splashWindow && !splashWindow.isDestroyed()) {
    splashWindow.destroy();
    splashWindow = null;
  }
  dialog.showMessageBoxSync({
    type: "error",
    title: "JARVIS — Backend-Fehler",
    message: "Das JARVIS-Backend konnte nicht gestartet werden.",
    detail:
      "Mögliche Ursachen:\n" +
      "• Python nicht gefunden (Python 3.10+ erforderlich)\n" +
      "• Abhängigkeiten fehlen (pip install -r requirements.txt)\n" +
      "• Port 8000 belegt\n\n" +
      "Backend-Verzeichnis: " + BACKEND_DIR + "\n" +
      "Python: " + findPython(),
    buttons: ["Beenden"],
  });
  app.isQuitting = true;
  app.quit();
}

// ── Tray ──────────────────────────────────────────────────────────────────────

function createTray() {
  const iconData =
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAALEwAACxMBAJqcGAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAADASURBVDiNpdMxCsJAEIXhb3ezUYtUFt7AO3gIL+ANPIiglWAheAELC8GrWFgoWFgECxvBQiHFvsDCQ8iyGzcZSCDgwMDwmHnD/DP8MSJiZkIIr0Qys0RE9wBmBoDEzMyZWUSuKSLeAGBmgJlFJCIioD0A4C8zM3M5AIBzDs45mBkAYIzBOYf3HiEEhBDgnMM5BwBSSkgpIaUEAJBSijHGWGstqioiIiIiIiIiIiIiIiIiIiIiIiIiIqKqiIioiIio2n0DKiIiIqKqiIioiIiIiIio2n3LkSk0AQAAAABJRU5ErkJggg==";

  const icon = nativeImage.createFromDataURL(iconData);
  tray = new Tray(icon.resize({ width: 16, height: 16 }));

  const menu = Menu.buildFromTemplate([
    {
      label: "JARVIS öffnen",
      click: () => {
        if (mainWindow) { mainWindow.show(); mainWindow.focus(); }
        else createMainWindow();
      },
    },
    { type: "separator" },
    {
      label: "Diagnose öffnen",
      click: () => shell.openExternal(`${BACKEND_URL}/diagnostics.html`),
    },
    { type: "separator" },
    {
      label: "Beenden",
      click: () => { app.isQuitting = true; stopBackend(); app.quit(); },
    },
  ]);

  tray.setToolTip("JARVIS — Startet...");
  tray.setContextMenu(menu);
  tray.on("click", () => {
    if (mainWindow) { mainWindow.show(); mainWindow.focus(); }
  });
  tray.on("double-click", () => {
    if (mainWindow) { mainWindow.show(); mainWindow.focus(); }
  });
}

// ── IPC ───────────────────────────────────────────────────────────────────────

ipcMain.on("window-minimize",  () => mainWindow?.minimize());
ipcMain.on("window-maximize",  () => {
  if (mainWindow?.isMaximized()) mainWindow.unmaximize();
  else mainWindow?.maximize();
});
ipcMain.on("window-close",     () => mainWindow?.hide());
ipcMain.handle("window-is-maximized", () => mainWindow?.isMaximized() ?? false);
ipcMain.handle("backend-url",  () => BACKEND_URL);

// Microphone permission
app.on("web-contents-created", (_, contents) => {
  contents.session.setPermissionRequestHandler((_, permission, cb) => {
    cb(permission === "media" || permission === "microphone");
  });
});

// ── Startup ───────────────────────────────────────────────────────────────────

app.whenReady().then(async () => {
  createTray();
  createSplash();

  setSplashStatus("Backend wird gestartet…");
  startBackend();

  try {
    await waitForBackend(45000);
    backendReady = true;
    setSplashStatus("Verbindung hergestellt. Lade Oberfläche…");
    tray?.setToolTip("JARVIS — Bereit");
    createMainWindow();
  } catch {
    showBackendError();
  }
});

app.on("activate", () => {
  if (!mainWindow) createMainWindow();
  else { mainWindow.show(); mainWindow.focus(); }
});

app.on("window-all-closed", () => {
  // Keep running in tray on Windows/Linux
  if (process.platform === "darwin") app.quit();
});

app.on("before-quit", () => {
  app.isQuitting = true;
  stopBackend();
});
