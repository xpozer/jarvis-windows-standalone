"""B12 M7 — Web Push via VAPID. Falls back gracefully if pywebpush is not installed."""
from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

from utils import log, read_json, write_json

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
VAPID_FILE = DATA_DIR / "vapid_keys.json"
SUBSCRIPTIONS_FILE = DATA_DIR / "push_subscriptions.json"


def _generate_vapid_keys() -> dict[str, str]:
    try:
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.backends import default_backend
        from cryptography.hazmat.primitives.serialization import (
            Encoding, PublicFormat, PrivateFormat, NoEncryption
        )
    except ImportError:
        return {}
    priv = ec.generate_private_key(ec.SECP256R1(), default_backend())
    pub = priv.public_key()
    priv_pem = priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()).decode()
    pub_bytes = pub.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    pub_b64 = base64.urlsafe_b64encode(pub_bytes).rstrip(b"=").decode()
    keys = {"private_key": priv_pem, "public_key": pub_b64}
    VAPID_FILE.write_text(json.dumps(keys, indent=2))
    return keys


def _load_vapid_keys() -> dict[str, str]:
    if VAPID_FILE.exists():
        try:
            return json.loads(VAPID_FILE.read_text())
        except Exception:
            pass
    return _generate_vapid_keys()


def get_public_key() -> str:
    return _load_vapid_keys().get("public_key", "")


def add_subscription(sub: dict[str, Any]) -> bool:
    if not sub.get("endpoint"):
        return False
    subs: list[dict] = read_json(SUBSCRIPTIONS_FILE, [])
    subs = [s for s in subs if s.get("endpoint") != sub["endpoint"]]
    subs.append(sub)
    write_json(SUBSCRIPTIONS_FILE, subs)
    return True


def remove_subscription(endpoint: str) -> bool:
    subs: list[dict] = read_json(SUBSCRIPTIONS_FILE, [])
    before = len(subs)
    subs = [s for s in subs if s.get("endpoint") != endpoint]
    write_json(SUBSCRIPTIONS_FILE, subs)
    return len(subs) < before


def send_to_all(title: str, body: str, action: str = "nudge") -> int:
    """Send Web Push to all subscribers. Returns count sent. Silent no-op if pywebpush unavailable."""
    try:
        from pywebpush import webpush, WebPushException  # type: ignore
    except ImportError:
        return 0
    keys = _load_vapid_keys()
    if not keys.get("private_key"):
        return 0
    subs: list[dict] = read_json(SUBSCRIPTIONS_FILE, [])
    if not subs:
        return 0
    sent = 0
    dead: list[str] = []
    payload = json.dumps({"title": title, "body": body, "action": action})
    for sub in subs:
        try:
            webpush(
                subscription_info=sub,
                data=payload,
                vapid_private_key=keys["private_key"],
                vapid_claims={"sub": "mailto:jarvis@local"},
                content_encoding="aes128gcm",
            )
            sent += 1
        except WebPushException as exc:
            status = getattr(exc, "response", None)
            status_code = status.status_code if status else 0
            if status_code in (404, 410):
                dead.append(sub.get("endpoint", ""))
            else:
                log("WARN", "Web Push fehlgeschlagen", error=str(exc))
        except Exception as exc:
            log("WARN", "Web Push fehlgeschlagen", error=str(exc))
    if dead:
        subs = [s for s in subs if s.get("endpoint") not in dead]
        write_json(SUBSCRIPTIONS_FILE, subs)
    return sent
