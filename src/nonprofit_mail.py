from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class MailClient(Protocol):
    def send(self, *, to: str, template_id: str, template_vars: dict[str, Any]) -> str: ...


class InfraiEmail:
    def __init__(self, key: str, base_url: str = "https://api.infrai.cc") -> None:
        self.key = key
        self.base_url = base_url

    def _request(self, method: str, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode(),
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
            method=method,
        )
        for attempt in range(4):
            try:
                with urlopen(request, timeout=30) as response:
                    status = response.status
                    raw = response.read()
                    headers = response.headers
            except HTTPError as error:
                status = error.code
                raw = error.read()
                headers = error.headers
            except URLError as error:
                raise RuntimeError(f"Infrai transport error: {error.reason}") from error

            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(str(error.get("code", "REQUEST_FAILED")), error, status)
            if status == 429 and attempt < 3:
                retry_after = headers.get("Retry-After")
                delay = float(retry_after) if retry_after else 2**attempt
                time.sleep(delay)
                continue
            return envelope
        raise RuntimeError("Infrai request did not complete")

    def create_template(self, *, name: str, subject: str, html: str) -> str:
        envelope = self._request("POST", "/v1/email/template/create", {"name": name, "subject": subject, "html": html})
        return str(envelope["data"]["template_id"])

    def send(self, *, to: str, template_id: str, template_vars: dict[str, Any]) -> str:
        envelope = self._request(
            "POST",
            "/v1/email/send",
            {"to": to, "template_id": template_id, "template_vars": template_vars},
        )
        return str(envelope["data"]["message_id"])


class _EmailNamespace:
    def __init__(self, client: InfraiEmail) -> None:
        self.client = client

    def send(self, **payload: Any) -> str:
        return self.client.send(**payload)


class _TemplateNamespace:
    def __init__(self, client: InfraiEmail) -> None:
        self.client = client

    def create(self, **payload: Any) -> str:
        return self.client.create_template(**payload)


class _InfraiNamespace:
    def __init__(self, client: InfraiEmail) -> None:
        self.email = _EmailNamespace(client)
        self.email.template = _TemplateNamespace(client)  # type: ignore[attr-defined]


@dataclass(frozen=True)
class MailEvent:
    kind: str
    recipient: str
    amount_cents: int = 0
    campaign_name: str = ""


TEMPLATES = {
    "donor-receipt": ("Your donation receipt", "<p>Thank you for your {{amount}} donation.</p>"),
    "volunteer-reminder": ("Your volunteer shift reminder", "<p>Thanks for showing up for {{campaign}}.</p>"),
    "campaign-report": ("Your campaign report", "<p>Here is the {{campaign}} campaign report.</p>"),
}


def choose_template(event: MailEvent) -> str:
    choices = {"donation": "donor-receipt", "volunteer_shift": "volunteer-reminder", "campaign_report": "campaign-report"}
    try:
        return choices[event.kind]
    except KeyError as error:
        raise ValueError(f"unsupported lifecycle event: {event.kind}") from error


def register_templates(infrai: Any, namespace: str = "nonprofit-example") -> dict[str, str]:
    ids = {}
    for name, (subject, html) in TEMPLATES.items():
        ids[name] = infrai.email.template.create(name=f"{namespace}-{name}", subject=subject, html=html)
    return ids


def send_event(infrai: Any, event: MailEvent, template_ids: dict[str, str]) -> str:
    template = choose_template(event)
    variables = {"amount": f"${event.amount_cents / 100:.2f}", "campaign": event.campaign_name or "our community"}
    return infrai.email.send(to=event.recipient, template_id=template_ids[template], template_vars=variables)


def configured_infrai() -> _InfraiNamespace:
    return _InfraiNamespace(InfraiEmail(os.environ["INFRAI_API_KEY"]))
