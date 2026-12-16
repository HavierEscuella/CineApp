"""External clients (Adaptees). In dry-run mode they only log what they would send."""

import logging
import smtplib
from email.message import EmailMessage

logger = logging.getLogger(__name__)


class SmtpMailClient:
    """Adaptee: sends HTML mail over SMTP."""

    def __init__(self, host: str, port: int, sender: str, dry_run: bool) -> None:
        self._host = host
        self._port = port
        self._sender = sender
        self._dry_run = dry_run

    def send_mail(self, to: str, subject: str, html: str) -> None:
        if self._dry_run:
            logger.info("[dry-run] email to %s: %s | %s", to, subject, html)
            return
        message = EmailMessage()
        message["From"], message["To"], message["Subject"] = self._sender, to, subject
        message.set_content(html, subtype="html")
        with smtplib.SMTP(self._host, self._port) as smtp:
            smtp.send_message(message)


class PushMessagingClient:
    """Adaptee: push delivery is out of scope (SPEC 1.3), so messages are only logged."""

    def __init__(self, dry_run: bool) -> None:
        self._dry_run = dry_run

    def send_to_token(self, token: str, payload: dict[str, str]) -> None:
        mode = "dry-run" if self._dry_run else "not delivered"
        logger.info("[%s] push to %s: %s", mode, token, payload)


class SandboxCardProcessor:
    """Adaptee: a card processor in test mode. Tokens that start with "tok_fail" are declined."""

    DECLINED_PREFIX = "tok_fail"

    def __init__(self) -> None:
        self._counter = 0

    def create_charge(
        self, amount_minor: int, currency: str, source: str, description: str
    ) -> dict[str, str]:
        self._counter += 1
        charge_id = f"ch_sandbox_{self._counter}"
        logger.info(
            "[sandbox] charge %s: %d %s (%s)", charge_id, amount_minor, currency, description
        )
        if not source or source.startswith(self.DECLINED_PREFIX):
            return {"id": charge_id, "status": "failed", "failure_message": "card declined"}
        return {"id": charge_id, "status": "succeeded"}
