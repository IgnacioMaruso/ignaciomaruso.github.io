from __future__ import annotations

import datetime as dt
import os
from typing import Any

import msal
import requests

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"


class GraphClient:
    def __init__(self, tenant_id: str, client_id: str, client_secret: str, scope: str) -> None:
        authority = f"https://login.microsoftonline.com/{tenant_id}"
        self.app = msal.ConfidentialClientApplication(
            client_id=client_id,
            authority=authority,
            client_credential=client_secret,
        )
        self.scope = [scope]

    def _token(self) -> str:
        result = self.app.acquire_token_for_client(scopes=self.scope)
        if "access_token" not in result:
            raise RuntimeError(f"No access token returned: {result}")
        return result["access_token"]

    def fetch_messages(self, mailbox_user: str, hours_back: int = 24, top: int = 200) -> list[dict[str, Any]]:
        cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours_back)).isoformat()
        filter_query = f"receivedDateTime ge {cutoff}"
        select = "id,conversationId,subject,from,receivedDateTime,bodyPreview,importance"
        url = (
            f"{GRAPH_ROOT}/users/{mailbox_user}/messages"
            f"?$top={top}&$filter={filter_query}&$select={select}&$orderby=receivedDateTime desc"
        )
        headers = {"Authorization": f"Bearer {self._token()}"}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        payload = response.json()
        return payload.get("value", [])


def build_client_from_env() -> GraphClient:
    tenant_id = os.environ["TENANT_ID"]
    client_id = os.environ["CLIENT_ID"]
    client_secret = os.environ["CLIENT_SECRET"]
    scope = os.environ.get("GRAPH_SCOPE", "https://graph.microsoft.com/.default")
    return GraphClient(tenant_id, client_id, client_secret, scope)
