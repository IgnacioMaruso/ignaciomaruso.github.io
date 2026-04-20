"""Gmail API integration: auth, retrieval, and labeling."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from utils import decode_base64url

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


@dataclass
class GmailMessage:
    message_id: str
    thread_id: str
    from_header: str
    subject: str
    snippet: str
    body: str
    label_ids: list[str]


class GmailClient:
    """Wrapper over Gmail API methods used by the triage process."""

    def __init__(self, credentials_path: Path, token_path: Path):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = self._build_service()

    def _build_service(self):
        creds = None
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(str(self.credentials_path), SCOPES)
                creds = flow.run_local_server(port=0)

            self.token_path.parent.mkdir(parents=True, exist_ok=True)
            self.token_path.write_text(creds.to_json(), encoding="utf-8")

        return build("gmail", "v1", credentials=creds)

    def list_messages(self, unread_only: bool, max_results: int, exclude_label_id: str | None = None) -> list[dict[str, Any]]:
        query_terms = ["in:inbox"]
        if unread_only:
            query_terms.append("is:unread")
        if exclude_label_id:
            query_terms.append(f"-label:{exclude_label_id}")

        query = " ".join(query_terms)

        response = (
            self.service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )
        return response.get("messages", [])

    def get_message(self, message_id: str) -> GmailMessage:
        raw_msg = (
            self.service.users()
            .messages()
            .get(userId="me", id=message_id, format="full")
            .execute()
        )

        payload = raw_msg.get("payload", {})
        headers = payload.get("headers", [])

        from_header = self._find_header(headers, "From")
        subject = self._find_header(headers, "Subject")
        snippet = raw_msg.get("snippet", "")
        body = self._extract_body(payload)

        return GmailMessage(
            message_id=raw_msg["id"],
            thread_id=raw_msg.get("threadId", ""),
            from_header=from_header,
            subject=subject,
            snippet=snippet,
            body=body,
            label_ids=raw_msg.get("labelIds", []),
        )

    def modify_labels(self, message_id: str, add_label_ids: list[str]) -> None:
        body = {"addLabelIds": add_label_ids, "removeLabelIds": []}
        self.service.users().messages().modify(userId="me", id=message_id, body=body).execute()

    def list_labels(self) -> dict[str, str]:
        response = self.service.users().labels().list(userId="me").execute()
        labels = response.get("labels", [])
        return {label["name"]: label["id"] for label in labels}

    def create_label(self, name: str) -> str:
        label_object = {
            "name": name,
            "labelListVisibility": "labelShow",
            "messageListVisibility": "show",
            "type": "user",
        }
        created = self.service.users().labels().create(userId="me", body=label_object).execute()
        return created["id"]

    @staticmethod
    def _find_header(headers: list[dict[str, str]], name: str) -> str:
        for header in headers:
            if header.get("name", "").lower() == name.lower():
                return header.get("value", "")
        return ""

    def _extract_body(self, payload: dict[str, Any]) -> str:
        if "parts" in payload:
            plain_text_chunks: list[str] = []
            for part in payload["parts"]:
                plain_text_chunks.extend(self._extract_body_from_part(part))
            return "\n".join(chunk for chunk in plain_text_chunks if chunk).strip()

        body_data = payload.get("body", {}).get("data", "")
        return decode_base64url(body_data)

    def _extract_body_from_part(self, part: dict[str, Any]) -> list[str]:
        mime_type = part.get("mimeType", "")
        if mime_type == "text/plain":
            data = part.get("body", {}).get("data", "")
            return [decode_base64url(data)] if data else []

        nested_parts = part.get("parts", [])
        chunks: list[str] = []
        for nested in nested_parts:
            chunks.extend(self._extract_body_from_part(nested))
        return chunks
