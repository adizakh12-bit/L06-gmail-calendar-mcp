"""Gmail helpers: search, read and create drafts. Nothing here sends or deletes."""

import base64
import re
from email.message import EmailMessage

from google_auth import gmail_service

MAX_BODY_CHARS = 20000


def _headers(payload: dict) -> dict:
    return {h["name"].lower(): h["value"] for h in payload.get("headers", [])}


def _decode(data: str) -> str:
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")


def _extract_body(payload: dict) -> str:
    plain, html = [], []

    def walk(part: dict) -> None:
        mime = part.get("mimeType", "")
        data = part.get("body", {}).get("data")
        if data and mime == "text/plain":
            plain.append(_decode(data))
        elif data and mime == "text/html":
            html.append(_decode(data))
        for child in part.get("parts", []) or []:
            walk(child)

    walk(payload)
    if plain:
        return "\n".join(plain).strip()
    if html:
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", "\n".join(html),
                      flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        return re.sub(r"\s+", " ", text).strip()
    return ""


def search_emails(query: str, max_results: int = 10) -> list[dict]:
    service = gmail_service()
    max_results = max(1, min(int(max_results), 50))
    result = service.users().messages().list(
        userId="me", q=query, maxResults=max_results).execute()

    emails = []
    for item in result.get("messages", []):
        msg = service.users().messages().get(
            userId="me", id=item["id"], format="metadata",
            metadataHeaders=["From", "To", "Subject", "Date"]).execute()
        headers = _headers(msg.get("payload", {}))
        emails.append({
            "id": msg["id"],
            "thread_id": msg.get("threadId"),
            "from": headers.get("from", ""),
            "to": headers.get("to", ""),
            "subject": headers.get("subject", ""),
            "date": headers.get("date", ""),
            "snippet": msg.get("snippet", ""),
        })
    return emails


def read_email(message_id: str) -> dict:
    service = gmail_service()
    msg = service.users().messages().get(
        userId="me", id=message_id, format="full").execute()
    payload = msg.get("payload", {})
    headers = _headers(payload)
    body = _extract_body(payload)
    truncated = len(body) > MAX_BODY_CHARS
    return {
        "id": msg["id"],
        "thread_id": msg.get("threadId"),
        "from": headers.get("from", ""),
        "to": headers.get("to", ""),
        "cc": headers.get("cc", ""),
        "subject": headers.get("subject", ""),
        "date": headers.get("date", ""),
        "labels": msg.get("labelIds", []),
        "body": body[:MAX_BODY_CHARS],
        "body_truncated": truncated,
    }


def create_draft(to: str, subject: str, body: str) -> dict:
    message = EmailMessage()
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")

    draft = gmail_service().users().drafts().create(
        userId="me", body={"message": {"raw": raw}}).execute()
    return {
        "draft_id": draft["id"],
        "message_id": draft.get("message", {}).get("id"),
        "status": "Draft saved in Gmail. It was NOT sent.",
    }
