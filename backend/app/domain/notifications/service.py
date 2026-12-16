"""NotificationService: picks the channel by ChannelType and sends through it."""

from app.domain.enums import ChannelType
from app.domain.errors import BusinessRuleError
from app.domain.notifications.channels import NotificationChannel, Recipient


class NotificationService:
    """Client of the Adapter pattern: works only with the NotificationChannel interface."""

    def __init__(self) -> None:
        self._channels: dict[ChannelType, NotificationChannel] = {}

    def register(self, channel_type: ChannelType, channel: NotificationChannel) -> None:
        self._channels[channel_type] = channel

    def notify(self, recipient: Recipient, message: str, channel_type: ChannelType) -> None:
        channel = self._channels.get(channel_type)
        if channel is None:
            raise BusinessRuleError(f"Channel {channel_type} is not configured")
        channel.send(recipient, message)
