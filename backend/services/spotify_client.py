from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from config import DATA_DIR

_CONFIG_FILE = DATA_DIR / "spotify_config.json"
_TOKEN_FILE = DATA_DIR / "spotify_token.json"
_SCOPE = "user-read-playback-state user-modify-playback-state user-read-currently-playing"

# In-memory storage for PKCE verifier (single-user desktop app)
_pending_verifier: str | None = None


def _load_config() -> dict[str, Any]:
    try:
        return json.loads(_CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_config(cfg: dict[str, Any]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    _CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


def _load_tokens() -> dict[str, Any]:
    try:
        return json.loads(_TOKEN_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_tokens(tokens: dict[str, Any]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    _TOKEN_FILE.write_text(json.dumps(tokens, ensure_ascii=False, indent=2), encoding="utf-8")


def _pkce_pair() -> tuple[str, str]:
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode()
    digest = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return verifier, challenge


def _api_request(method: str, url: str, *, token: str, body: dict | None = None) -> dict[str, Any]:
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {"ok": True}
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            err = json.loads(raw)
        except Exception:
            err = {"error": str(exc)}
        return {"error": err}


def _get_access_token() -> str | None:
    """Return a valid access token, refreshing if needed."""
    import time
    tokens = _load_tokens()
    if not tokens:
        return None
    expires_at = tokens.get("expires_at", 0)
    if time.time() < expires_at - 30:
        return tokens.get("access_token")
    # Refresh
    cfg = _load_config()
    client_id = cfg.get("client_id", "")
    redirect_uri = cfg.get("redirect_uri", "http://localhost:8000/spotify/auth-callback")
    if not client_id or not tokens.get("refresh_token"):
        return None
    params = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": tokens["refresh_token"],
        "client_id": client_id,
    }).encode()
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=params,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            new_tokens = json.loads(resp.read())
        import time as _time
        new_tokens["expires_at"] = _time.time() + new_tokens.get("expires_in", 3600)
        if not new_tokens.get("refresh_token"):
            new_tokens["refresh_token"] = tokens["refresh_token"]
        _save_tokens(new_tokens)
        return new_tokens.get("access_token")
    except Exception:
        return None


# --- Public API ---

def is_configured() -> bool:
    cfg = _load_config()
    return bool(cfg.get("client_id"))


def is_connected() -> bool:
    return bool(_load_tokens().get("access_token"))


def set_client_id(client_id: str, redirect_uri: str = "http://localhost:8000/spotify/auth-callback") -> None:
    _save_config({"client_id": client_id.strip(), "redirect_uri": redirect_uri.strip()})


def get_auth_url() -> dict[str, Any]:
    global _pending_verifier
    cfg = _load_config()
    client_id = cfg.get("client_id", "")
    if not client_id:
        return {"ok": False, "error": "Spotify Client-ID nicht konfiguriert"}
    redirect_uri = cfg.get("redirect_uri", "http://localhost:8000/spotify/auth-callback")
    verifier, challenge = _pkce_pair()
    _pending_verifier = verifier
    params = urllib.parse.urlencode({
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "code_challenge_method": "S256",
        "code_challenge": challenge,
        "scope": _SCOPE,
    })
    return {"ok": True, "url": f"https://accounts.spotify.com/authorize?{params}"}


def exchange_code(code: str) -> dict[str, Any]:
    global _pending_verifier
    import time
    cfg = _load_config()
    client_id = cfg.get("client_id", "")
    redirect_uri = cfg.get("redirect_uri", "http://localhost:8000/spotify/auth-callback")
    if not _pending_verifier:
        return {"ok": False, "error": "Kein ausstehender PKCE-Verifier. Bitte erneut /spotify/auth-url aufrufen."}
    params = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
        "client_id": client_id,
        "code_verifier": _pending_verifier,
    }).encode()
    _pending_verifier = None
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=params,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            tokens = json.loads(resp.read())
        tokens["expires_at"] = time.time() + tokens.get("expires_in", 3600)
        _save_tokens(tokens)
        return {"ok": True, "connected": True}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "error": exc.read().decode(errors="replace")}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def disconnect() -> None:
    try:
        _TOKEN_FILE.unlink(missing_ok=True)
    except Exception:
        pass


def search_track(query: str, limit: int = 5) -> dict[str, Any]:
    token = _get_access_token()
    if not token:
        return {"ok": False, "error": "Nicht verbunden. Bitte zuerst /spotify/auth-url öffnen."}
    url = "https://api.spotify.com/v1/search?" + urllib.parse.urlencode({
        "q": query, "type": "track", "limit": max(1, min(limit, 20)),
    })
    result = _api_request("GET", url, token=token)
    if "error" in result:
        return {"ok": False, "error": result["error"]}
    tracks = result.get("tracks", {}).get("items", [])
    return {
        "ok": True,
        "tracks": [
            {
                "uri": t["uri"],
                "name": t["name"],
                "artist": ", ".join(a["name"] for a in t.get("artists", [])),
                "album": t.get("album", {}).get("name", ""),
                "duration_ms": t.get("duration_ms", 0),
            }
            for t in tracks
        ],
    }


def play_uri(uri: str) -> dict[str, Any]:
    token = _get_access_token()
    if not token:
        return {"ok": False, "error": "Nicht verbunden"}
    result = _api_request(
        "PUT",
        "https://api.spotify.com/v1/me/player/play",
        token=token,
        body={"uris": [uri]},
    )
    if "error" in result:
        return {"ok": False, "error": result["error"]}
    return {"ok": True, "playing": uri}


def play_by_query(query: str) -> dict[str, Any]:
    """Search and play the first result."""
    search = search_track(query, limit=1)
    if not search.get("ok") or not search.get("tracks"):
        return {"ok": False, "error": f"Kein Ergebnis für '{query}'"}
    track = search["tracks"][0]
    play = play_uri(track["uri"])
    if play.get("ok"):
        return {"ok": True, "playing": track}
    return play


def pause() -> dict[str, Any]:
    token = _get_access_token()
    if not token:
        return {"ok": False, "error": "Nicht verbunden"}
    result = _api_request("PUT", "https://api.spotify.com/v1/me/player/pause", token=token)
    if "error" in result:
        return {"ok": False, "error": result["error"]}
    return {"ok": True, "action": "pause"}


def resume() -> dict[str, Any]:
    token = _get_access_token()
    if not token:
        return {"ok": False, "error": "Nicht verbunden"}
    result = _api_request("PUT", "https://api.spotify.com/v1/me/player/play", token=token)
    if "error" in result:
        return {"ok": False, "error": result["error"]}
    return {"ok": True, "action": "resume"}


def get_current() -> dict[str, Any]:
    token = _get_access_token()
    if not token:
        return {"ok": False, "error": "Nicht verbunden"}
    result = _api_request("GET", "https://api.spotify.com/v1/me/player/currently-playing", token=token)
    if "error" in result:
        return {"ok": False, "error": result["error"]}
    if not result:
        return {"ok": True, "playing": False, "track": None}
    item = result.get("item") or {}
    return {
        "ok": True,
        "playing": result.get("is_playing", False),
        "track": {
            "uri": item.get("uri"),
            "name": item.get("name"),
            "artist": ", ".join(a["name"] for a in item.get("artists", [])),
            "album": item.get("album", {}).get("name"),
            "progress_ms": result.get("progress_ms", 0),
            "duration_ms": item.get("duration_ms", 0),
        } if item else None,
    }
