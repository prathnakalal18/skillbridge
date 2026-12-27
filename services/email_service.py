"""Flask-Mail notification service with user preference checks & anti-spam deduplication."""

import logging
from flask import current_app
from flask_mail import Mail, Message
from models import Notification, db

mail = Mail()
logger = logging.getLogger("skillbridge.mail")


def create_notification(
    user,
    title: str,
    message: str,
    category: str = "info",
    link: str = "",
    dedupe_key: str | None = None,
    send_email: bool = False,
    email_subject: str | None = None,
    preference_attr: str | None = None,
) -> Notification | None:
    """
    Create an in-app notification and optionally dispatch an email via Flask-Mail.
    Respects dedupe_key to avoid sending duplicate emails or repeated alerts.
    """
    if dedupe_key:
        existing = Notification.query.filter_by(user_id=user.id, dedupe_key=dedupe_key).first()
        if existing:
            return existing

    email_sent = False
    should_email = send_email and getattr(user, "email_notifications_enabled", True)
    if should_email and preference_attr:
        should_email = bool(getattr(user, preference_attr, True))

    if should_email:
        email_sent = send_skillbridge_email(
            recipient=user.email,
            subject=email_subject or f"SkillBridge – {title}",
            body=message,
        )

    notif = Notification(
        user_id=user.id,
        title=title,
        message=message,
        category=category,
        link=link,
        is_read=False,
        email_sent=email_sent,
        dedupe_key=dedupe_key,
    )
    db.session.add(notif)
    db.session.commit()
    return notif


def send_skillbridge_email(recipient: str, subject: str, body: str) -> bool:
    """
    Send an email via Flask-Mail.
    When MAIL_SUPPRESS_SEND=true (local development), logs the message safely without crashing.
    """
    try:
        msg = Message(
            subject=subject,
            recipients=[recipient],
            body=(
                f"{body}\n\n"
                "— SkillBridge Team\n"
                "Analyze Your Skills. Discover Your Potential. Build Your Future."
            ),
        )
        if current_app.config.get("MAIL_SUPPRESS_SEND", True):
            logger.info("[MAIL-DEMO] To=%s | Subject=%s | Body=%s", recipient, subject, body.replace("\n", " "))
            return True
        mail.send(msg)
        return True
    except Exception as exc:
        logger.warning("Email delivery failed for %s: %s", recipient, exc)
        return False
