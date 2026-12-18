"""Amazon SNS email alert and administrative notification service."""
from __future__ import annotations

import uuid
from typing import Any

from botocore.exceptions import BotoCoreError, ClientError

from config import Config
from db.dynamo_client import create_sns_client
from db.repository import DynamoRepository
from services.geo_service import utc_now_iso


class NotificationService:
    """Publishes transit alerts via Amazon SNS and persists delivery status."""

    VALID_TYPES = (
        "Route Change",
        "Bus Delay",
        "Service Disruption",
        "Schedule Update",
        "Announcement",
    )

    def __init__(self, repo: DynamoRepository, config: Config, sns_client=None) -> None:
        self.repo = repo
        self.config = config
        self._sns = sns_client

    def _get_sns(self):
        if self._sns is not None:
            return self._sns
        return create_sns_client(self.config)

    def subscribe_passenger_email(
        self, passenger_id: str, email: str, route_id: str
    ) -> dict[str, Any]:
        """Register passenger alert subscription and subscribe email to Amazon SNS topic if live."""
        sub_id = f"sub-{uuid.uuid4().hex[:10]}"
        sns_status = "LOCAL_RECORDED"
        sns_sub_arn = None

        if not self.config.SNS_USE_MOCK and self.config.SNS_TOPIC_ARN:
            try:
                resp = self._get_sns().subscribe(
                    TopicArn=self.config.SNS_TOPIC_ARN,
                    Protocol="email",
                    Endpoint=email,
                    ReturnSubscriptionArn=True,
                )
                sns_sub_arn = resp.get("SubscriptionArn")
                sns_status = "PENDING_CONFIRMATION"
            except (BotoCoreError, ClientError) as exc:
                sns_status = f"SNS_ERROR: {exc}"

        item = {
            "subscription_id": sub_id,
            "passenger_id": passenger_id,
            "email": email.strip().lower(),
            "route_id": route_id,
            "channel": "email",
            "sns_status": sns_status,
            "sns_subscription_arn": sns_sub_arn,
            "created_at": utc_now_iso(),
        }
        self.repo.put("AlertSubscriptions", item, ("subscription_id",))
        return item

    def send_admin_notification(
        self,
        title: str,
        message: str,
        notification_type: str,
        route_id: str | None,
        bus_id: str | None,
        sent_by_admin_id: str,
    ) -> dict[str, Any]:
        """Publish transit alert through Amazon SNS and store delivery metadata."""
        if notification_type not in self.VALID_TYPES:
            raise ValueError(f"notification_type must be one of {self.VALID_TYPES}")

        notif_id = f"notif-{uuid.uuid4().hex[:10]}"
        subs = (
            self.repo.get_subscriptions_by_route(route_id)
            if route_id
            else self.repo.list_all("AlertSubscriptions")
        )
        recipient_count = len(subs)

        delivery_status = "Delivered (Simulated SNS)"
        sns_message_id = f"mock-sns-{uuid.uuid4().hex[:12]}"

        if not self.config.SNS_USE_MOCK and self.config.SNS_TOPIC_ARN:
            try:
                subject = f"[City Bus {notification_type}] {title}"[:100]
                resp = self._get_sns().publish(
                    TopicArn=self.config.SNS_TOPIC_ARN,
                    Subject=subject,
                    Message=f"{title}\n\nType: {notification_type}\nRoute: {route_id or 'All'}\nBus: {bus_id or 'All'}\n\n{message}",
                    MessageAttributes={
                        "notification_type": {
                            "DataType": "String",
                            "StringValue": notification_type,
                        }
                    },
                )
                sns_message_id = resp.get("MessageId", "")
                delivery_status = "Delivered via Amazon SNS"
            except (BotoCoreError, ClientError) as exc:
                delivery_status = f"Failed: {exc}"
                sns_message_id = ""

        record = {
            "notification_id": notif_id,
            "title": title.strip(),
            "message": message.strip(),
            "notification_type": notification_type,
            "route_id": route_id or "ALL",
            "bus_id": bus_id or "ALL",
            "recipient_count": recipient_count,
            "delivery_status": delivery_status,
            "sns_message_id": sns_message_id,
            "sent_by": sent_by_admin_id,
            "created_at": utc_now_iso(),
        }
        self.repo.put("Notifications", record, ("notification_id",))
        return record
