from __future__ import annotations

import email as email_lib
import imaplib
import json
import re
import smtplib
import os
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.header import decode_header
from typing import Any

from utils import log

# Config from environment (set in .env)
IMAP_HOST = os.getenv("EMAIL_IMAP_HOST", "")
IMAP_PORT = int(os.getenv("EMAIL_IMAP_PORT", "993"))
SMTP_HOST = os.getenv("EMAIL_SMTP_HOST", "")
SMTP_PORT = int(os.getenv("EMAIL_SMTP_PORT", "587"))
EMAIL_USER = os.getenv("EMAIL_USER", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")


def _configured() -> bool:
    return bool(IMAP_HOST and EMAIL_USER and EMAIL_PASSWORD)


def status() -> dict[str, Any]:
    if not _configured():
        return {
            "configured": False,
            "hint": "Set EMAIL_IMAP_HOST, EMAIL_USER, EMAIL_PASSWORD in .env",
        }
    try:
        conn = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        conn.login(EMAIL_USER, EMAIL_PASSWORD)
        conn.logout()
        return {"configured": True, "connected": True, "user": EMAIL_USER}
    except Exception as e:
        return {"configured": True, "connected": False, "error": str(e)}


def _decode_header_value(value: str) -> str:
    parts = decode_header(value)
    decoded = []
    for part, charset in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return " ".join(decoded)


def _parse_message(msg_data: bytes) -> dict[str, Any]:
    msg = email_lib.message_from_bytes(msg_data)
    subject = _decode_header_value(msg.get("Subject", ""))
    sender = _decode_header_value(msg.get("From", ""))
    date_str = msg.get("Date", "")
    msg_id = msg.get("Message-ID", "").strip()

    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            cd = str(part.get("Content-Disposition", ""))
            if ct == "text/plain" and "attachment" not in cd:
                try:
                    body = part.get_payload(decode=True).decode(
                        part.get_content_charset() or "utf-8", errors="replace"
                    )
                    break
                except Exception:
                    pass
    else:
        try:
            body = msg.get_payload(decode=True).decode(
                msg.get_content_charset() or "utf-8", errors="replace"
            )
        except Exception:
            body = ""

    return {
        "id": msg_id,
        "subject": subject,
        "from": sender,
        "date": date_str,
        "body": body[:2000],  # cap body length
        "snippet": body[:200].replace("\n", " ").strip(),
    }


def fetch_inbox(limit: int = 10, folder: str = "INBOX") -> list[dict[str, Any]]:
    if not _configured():
        return []
    try:
        conn = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        conn.login(EMAIL_USER, EMAIL_PASSWORD)
        conn.select(folder)
        _, data = conn.search(None, "ALL")
        msg_ids = data[0].split()
        # take the last `limit` messages
        selected = msg_ids[-limit:] if len(msg_ids) >= limit else msg_ids
        selected = list(reversed(selected))  # newest first

        messages = []
        for num in selected:
            _, msg_data = conn.fetch(num, "(RFC822)")
            if msg_data and msg_data[0]:
                parsed = _parse_message(msg_data[0][1])
                parsed["seq"] = num.decode()
                messages.append(parsed)

        conn.logout()
        log("INFO", "email.fetch", count=len(messages))
        return messages
    except Exception as e:
        log("WARN", "email.fetch.failed", error=str(e))
        return []


def fetch_message(seq: str) -> dict[str, Any] | None:
    if not _configured():
        return None
    try:
        conn = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        conn.login(EMAIL_USER, EMAIL_PASSWORD)
        conn.select("INBOX")
        _, msg_data = conn.fetch(seq.encode(), "(RFC822)")
        conn.logout()
        if msg_data and msg_data[0]:
            parsed = _parse_message(msg_data[0][1])
            parsed["seq"] = seq
            return parsed
        return None
    except Exception as e:
        log("WARN", "email.fetch_message.failed", error=str(e))
        return None


def send_email(to: str, subject: str, body: str, reply_to_id: str | None = None) -> dict[str, Any]:
    if not _configured():
        return {"ok": False, "error": "Email not configured"}
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_USER
        msg["To"] = to
        msg["Subject"] = subject
        if reply_to_id:
            msg["In-Reply-To"] = reply_to_id
            msg["References"] = reply_to_id
        msg.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_USER, to, msg.as_string())

        log("INFO", "email.sent", to=to, subject=subject)
        return {"ok": True, "to": to, "subject": subject}
    except Exception as e:
        log("WARN", "email.send.failed", error=str(e))
        return {"ok": False, "error": str(e)}


def digest(limit: int = 5) -> dict[str, Any]:
    """Summarized inbox for briefing integration."""
    messages = fetch_inbox(limit=limit)
    return {
        "count": len(messages),
        "messages": [
            {"from": m["from"], "subject": m["subject"], "snippet": m["snippet"], "date": m["date"]}
            for m in messages
        ],
    }


def generate_draft(
    prompt: str,
    to: str = "",
    context: str = "",
    reply_to_seq: str | None = None,
    language: str = "de",
) -> dict[str, Any]:
    from services.llm_router import chat

    reply_context = ""
    original_to = to
    if reply_to_seq:
        msg = fetch_message(reply_to_seq)
        if msg:
            reply_context = (
                f"Original-E-Mail von: {msg['from']}\n"
                f"Betreff: {msg['subject']}\n"
                f"Inhalt: {msg['snippet']}\n\n"
            )
            if not original_to:
                original_to = msg["from"]

    lang_instruction = "auf Deutsch" if language == "de" else "in English"
    system_prompt = (
        f"Du bist ein professioneller E-Mail-Assistent. "
        f"Verfasse eine E-Mail {lang_instruction}. "
        f'Antworte ausschließlich mit gültigem JSON im Format: {{"subject": "...", "body": "..."}} '
        f"Kein Text außerhalb des JSON."
    )

    user_content = ""
    if reply_context:
        user_content += f"Kontext (zu beantwortende E-Mail):\n{reply_context}\n"
    if context:
        user_content += f"Zusätzlicher Kontext: {context}\n"
    user_content += f"Aufgabe: {prompt}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    try:
        result = chat(messages=messages, temperature=0.4, max_tokens=800)
        raw = str(result.get("response") or "").strip()
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        parsed = json.loads(match.group() if match else raw)
        return {
            "ok": True,
            "draft": {
                "to": original_to,
                "subject": str(parsed.get("subject", "")),
                "body": str(parsed.get("body", "")),
            },
            "model": result.get("model"),
        }
    except (json.JSONDecodeError, AttributeError):
        return {
            "ok": True,
            "draft": {"to": original_to, "subject": "", "body": raw},
            "model": result.get("model"),
            "parse_warning": "LLM did not return valid JSON",
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
