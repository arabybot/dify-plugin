"""Calls to ArabyBot: the WhatsApp send API and the free Arab phone number API."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

SEND_API = "https://app.arabybot.com/api/v1"
PHONE_API = "https://arabybot.com/api/v1/phone"
TIMEOUT = 30
USER_AGENT = "arabybot-dify/0.0.1"


class ArabyBotError(Exception):
    """A refusal or a failure, in words that can be shown to the person."""


class _StayOnHost(urllib.request.HTTPRedirectHandler):
    """A redirect is never followed, so the key cannot travel to another address."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001, ANN201
        return None


def _read(request: urllib.request.Request) -> tuple[int, dict[str, Any]]:
    # Built here and not at import: the Dify SDK replaces parts of ssl when it loads.
    opener = urllib.request.build_opener(_StayOnHost())
    try:
        with opener.open(request, timeout=TIMEOUT) as answer:
            status, raw = answer.status, answer.read()
    except urllib.error.HTTPError as err:
        status, raw = err.code, err.read()
    except (urllib.error.URLError, TimeoutError, OSError) as err:
        raise ArabyBotError(f"Could not reach ArabyBot ({type(err).__name__}).") from None
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        data = None
    if not isinstance(data, dict):
        raise ArabyBotError(f"ArabyBot answered HTTP {status} without JSON.")
    return status, data


def call(credentials: dict[str, Any], method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
    """One call to the send API. A refusal becomes an ArabyBotError with its code."""
    key = str(credentials.get("api_key") or "").strip()
    if not key:
        raise ArabyBotError("Add your ArabyBot send key in the plugin's settings first.")
    payload = None
    headers = {"Accept": "application/json", "Authorization": f"Bearer {key}", "User-Agent": USER_AGENT}
    if body is not None:
        payload = json.dumps({k: v for k, v in body.items() if v not in (None, "", [])}, ensure_ascii=False).encode()
        headers["Content-Type"] = "application/json"
    status, data = _read(urllib.request.Request(SEND_API + path, data=payload, headers=headers, method=method))
    if status == 202 and data.get("success") is False:
        # WhatsApp gave no clear answer: the message may have left, so a second send could reach the person twice.
        raise ArabyBotError(
            f"WhatsApp has not confirmed this message yet, so do not send it again. "
            f"Check it with Message Status, id {data.get('id')}."
        )
    if status >= 300 or data.get("success") is False:
        code = data.get("error_code") or f"HTTP_{status}"
        raise ArabyBotError(f"{data.get('message_en') or data.get('message') or 'ArabyBot refused the call.'} ({code})")
    return data


def phone(number: str, country: str | None) -> dict[str, Any]:
    """The free number check. It takes no key, and none is sent."""
    query = {"number": number}
    if country:
        query["country"] = country.upper()
    url = PHONE_API + "?" + urllib.parse.urlencode(query)
    status, data = _read(urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT}))
    if status >= 300 and "valid" not in data:
        raise ArabyBotError(str(data.get("message") or data.get("error") or f"HTTP {status}"))
    return data


def text(parameters: dict[str, Any], name: str, required: bool = False) -> str:
    value = str(parameters.get(name) or "").strip()
    if required and not value:
        raise ArabyBotError(f"{name} is required.")
    return value


def values(raw: Any) -> list[str] | dict[str, str] | None:
    """Template values: a JSON list by order, a JSON object by name, or one plain value."""
    if raw in (None, "", []):
        return None
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return [raw.strip()]
    if isinstance(raw, dict):
        return {str(k): str(v) for k, v in raw.items()}
    if isinstance(raw, list):
        return [str(v) for v in raw]
    return [str(raw)]
