#!/usr/bin/env python3
"""JARVIS Knowledge Watcher — standalone background service."""
from __future__ import annotations

import base64
import json
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
WATCH_DIR = BASE_DIR / "backend" / "knowledge" / "raw"
CLAUDE_MD = BASE_DIR / "backend" / "knowledge" / "CLAUDE.md"
WIKI_DIR = BASE_DIR / "wiki"
OUTPUT_DIR = BASE_DIR / "backend" / "knowledge" / "output"
GRAPH_EVENTS = OUTPUT_DIR / "graph-events.jsonl"
LOG_FILE = BASE_DIR / "logs" / "knowledge_watcher.log"

for _d in (WATCH_DIR, OUTPUT_DIR, LOG_FILE.parent):
    _d.mkdir(parents=True, exist_ok=True)

# ── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("knowledge_watcher")

SUPPORTED = {".md", ".txt", ".pdf", ".png", ".jpg", ".jpeg"}
CLUSTERS = {"sap-fsm", "vde-dguv", "im-lernen", "projekte", "persoenlich"}
CLUSTER_DISPLAY = {
    "sap-fsm": "SAP PM / FSM",
    "vde-dguv": "VDE / DGUV",
    "im-lernen": "Industriemeister Lernen",
    "projekte": "Projekte",
    "persoenlich": "Persönlich",
}
MODEL = "claude-sonnet-4-6"


# ── Environment ────────────────────────────────────────────────────────────
def _load_env() -> None:
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


# ── Claude calls ───────────────────────────────────────────────────────────
def _system_prompt() -> str:
    return CLAUDE_MD.read_text(encoding="utf-8") if CLAUDE_MD.exists() else "You are a knowledge librarian."


def _call_text(user_text: str) -> str:
    import anthropic
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    client = anthropic.Anthropic(api_key=key)
    msg = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        system=_system_prompt(),
        messages=[{"role": "user", "content": user_text}],
    )
    return msg.content[0].text


def _call_image(path: Path, media_type: str) -> str:
    import anthropic
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    client = anthropic.Anthropic(api_key=key)
    data = base64.standard_b64encode(path.read_bytes()).decode()
    msg = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        system=_system_prompt(),
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": data}},
                {"type": "text", "text": "Extract all knowledge from this image as structured text, then process per CLAUDE.md spec."},
            ],
        }],
    )
    return msg.content[0].text


# ── Response parsing ───────────────────────────────────────────────────────
def _parse(raw: str) -> tuple[str, str, str, dict]:
    cluster_m = re.search(r"^CLUSTER:\s*(\S+)", raw, re.MULTILINE)
    filename_m = re.search(r"^FILENAME:\s*(\S+\.md)", raw, re.MULTILINE)
    article_m = re.search(r"^ARTICLE:\n(.*?)^GRAPH_EVENT:", raw, re.MULTILINE | re.DOTALL)
    event_m = re.search(r"^GRAPH_EVENT:\n(\{.*?\})\s*$", raw, re.MULTILINE | re.DOTALL)

    if not (cluster_m and filename_m and article_m and event_m):
        raise ValueError(f"Parse failed. Response:\n{raw[:600]}")

    cluster = cluster_m.group(1).strip().lower()
    if cluster not in CLUSTERS:
        log.warning("Unknown cluster '%s', defaulting to projekte", cluster)
        cluster = "projekte"

    filename = filename_m.group(1).strip().lower()
    article = article_m.group(1).strip()
    event = json.loads(event_m.group(1).strip())
    event["timestamp"] = datetime.now(timezone.utc).isoformat()
    return cluster, filename, article, event


# ── Wiki writes ────────────────────────────────────────────────────────────
def _write_article(cluster: str, filename: str, article: str) -> None:
    out_dir = WIKI_DIR / cluster
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / filename).write_text(article, encoding="utf-8")


def _update_cluster_index(cluster: str, filename: str, article: str) -> None:
    index = WIKI_DIR / cluster / "_index.md"
    title_m = re.search(r"^#\s+(.+)$", article, re.MULTILINE)
    title = title_m.group(1).strip() if title_m else filename.replace(".md", "").replace("-", " ").title()
    body_lines = [l for l in article.splitlines() if l.strip() and not l.startswith("#")]
    summary = (body_lines[0][:100] + "…") if body_lines and len(body_lines[0]) > 100 else (body_lines[0] if body_lines else "—")
    row = f"| [{title}]({filename}) | {summary} |"

    if index.exists():
        content = index.read_text(encoding="utf-8")
        if "_Keine Artikel vorhanden._" in content:
            content = content.replace("_Keine Artikel vorhanden._", row)
        elif row not in content:
            content = content.rstrip() + "\n" + row + "\n"
        index.write_text(content, encoding="utf-8")
    else:
        index.write_text(
            f"# Cluster: {cluster}\n\n| Artikel | Zusammenfassung |\n|---------|----------------|\n{row}\n",
            encoding="utf-8",
        )


def _update_master_index() -> None:
    master = WIKI_DIR / "_master-index.md"
    rows = []
    for cluster, display in CLUSTER_DISPLAY.items():
        d = WIKI_DIR / cluster
        count = len([f for f in d.glob("*.md") if f.name != "_index.md"]) if d.exists() else 0
        rows.append(f"| {display} | [{cluster}/](_index.md) | {count} |")
    today = datetime.now().strftime("%Y-%m-%d")
    master.write_text(
        "# JARVIS Wiki — Master Index\n\n"
        "| Cluster | Ordner | Artikel |\n"
        "|---------|--------|----------|\n"
        + "\n".join(rows)
        + f"\n\n_Zuletzt aktualisiert: {today}_\n",
        encoding="utf-8",
    )


def _append_graph_event(event: dict) -> None:
    with GRAPH_EVENTS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


# ── Main processing ────────────────────────────────────────────────────────
def process_file(path: Path) -> None:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        log.info("Skipping unsupported: %s", path.name)
        return

    log.info("Processing: %s", path.name)

    if suffix in {".md", ".txt"}:
        raw = _call_text(path.read_text(encoding="utf-8", errors="replace"))
    elif suffix == ".pdf":
        import pdfplumber
        pages: list[str] = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                pages.append(page.extract_text() or "")
        raw = _call_text("\n\n".join(pages))
    else:
        media_type = "image/png" if suffix == ".png" else "image/jpeg"
        raw = _call_image(path, media_type)

    cluster, filename, article, event = _parse(raw)
    _write_article(cluster, filename, article)
    _update_cluster_index(cluster, filename, article)
    _update_master_index()
    _append_graph_event(event)
    path.unlink()
    log.info("Done: %s → wiki/%s/%s", path.name, cluster, filename)


# ── Watchdog handler ───────────────────────────────────────────────────────
class RawHandler(FileSystemEventHandler):
    def on_created(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return
        p = Path(str(event.src_path))
        time.sleep(0.5)
        if not p.exists():
            return
        try:
            process_file(p)
        except Exception as exc:
            log.error("Failed %s: %s", p.name, exc, exc_info=True)


def run_watcher() -> None:
    log.info("Watching %s", WATCH_DIR)
    observer = Observer()
    observer.schedule(RawHandler(), str(WATCH_DIR), recursive=False)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        observer.stop()
        observer.join()


if __name__ == "__main__":
    _load_env()
    while True:
        try:
            run_watcher()
        except KeyboardInterrupt:
            log.info("Stopped.")
            break
        except Exception as exc:
            log.critical("Watcher crashed: %s — restarting in 5 s", exc, exc_info=True)
            time.sleep(5)
