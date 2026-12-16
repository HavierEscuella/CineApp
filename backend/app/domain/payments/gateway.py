"""Adapter (GoF): brings an external card processor to the PaymentGateway interface.

The processor (Adaptee) works in kopecks and returns a loose dict; the adapter converts our
PaymentRequest into that call and the answer into a PaymentResult, so SubscriptionFacade
never depends on the vendor's API.
"""

from dataclasses import dataclass
from typing import Protocol

CURRENCY = "UAH"
KOPECKS_IN_UAH = 100
SUCCEEDED = "succeeded"


@dataclass(frozen=True)
class PaymentRequest:
    user_id: int
    amount_uah: int
    description: str
    card_token: str


@dataclass(frozen=True)
class PaymentResult:
    success: bool
    reference: str
    reason: str = ""


class PaymentGateway(Protocol):
    """Adapter: Target. The one interface the application knows."""

    def charge(self, request: PaymentRequest) -> PaymentResult: ...


class CardProcessorClient(Protocol):
    """Adaptee interface: a Stripe-style client."""

    def create_charge(
        self, amount_minor: int, currency: str, source: str, description: str
    ) -> dict[str, str]: ...


class CardPaymentAdapter:
    """Adapter: wraps a CardProcessorClient."""

    def __init__(self, client: CardProcessorClient) -> None:
        self._client = client

    def charge(self, request: PaymentRequest) -> PaymentResult:
        response = self._client.create_charge(
            amount_minor=request.amount_uah * KOPECKS_IN_UAH,
            currency=CURRENCY,
            source=request.card_token,
            description=request.description,
        )
        succeeded = response.get("status") == SUCCEEDED
        return PaymentResult(
            success=succeeded,
            reference=response.get("id", ""),
            reason="" if succeeded else response.get("failure_message", "declined"),
        )
