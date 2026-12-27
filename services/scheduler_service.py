"""Background reminder scheduler using APScheduler for learning task deadlines."""

import logging
from datetime import timedelta

from models import LearningTask, User, db, utcnow
from services.email_service import create_notification

logger = logging.getLogger("skillbridge.scheduler")
_scheduler = None


def check_task_deadlines(app) -> dict:
    """
    Scan incomplete learning tasks and send deduplicated reminders for:
    - Approaching deadlines (due within next 48 hours)
    - Overdue incomplete tasks
    """
    stats = {"approaching_sent": 0, "overdue_sent": 0}
    with app.app_context():
        now = utcnow()
        soon = now + timedelta(hours=48)

        tasks = LearningTask.query.filter(
            LearningTask.status != "Completed",
            LearningTask.deadline.isnot(None),
        ).all()

        for task in tasks:
            user = db.session.get(User, task.user_id)
            if not user or not user.is_active:
                continue

            # Overdue reminder (sent once per task)
            if task.deadline < now and not task.overdue_email_sent:
                create_notification(
                    user=user,
                    title="Overdue Learning Task Reminder",
                    message=(
                        f"You have an incomplete learning task '{task.title}' in your SkillBridge dashboard "
                        f"(was due {task.deadline.strftime('%d %b %Y')}). "
                        f"Continue your learning roadmap to improve your skills and career readiness."
                    ),
                    category="deadline",
                    link="/learning/roadmap",
                    dedupe_key=f"task-overdue-{task.id}",
                    send_email=True,
                    email_subject="SkillBridge – Learning Task Reminder",
                    preference_attr="notify_task_overdue",
                )
                task.overdue_email_sent = True
                stats["overdue_sent"] += 1

            # Approaching deadline reminder (within 48h, sent once per task)
            elif now <= task.deadline <= soon and not task.approaching_email_sent:
                create_notification(
                    user=user,
                    title="Task Deadline Approaching",
                    message=(
                        f"Friendly reminder: Your SkillBridge learning task '{task.title}' "
                        f"is due on {task.deadline.strftime('%d %b %Y')}. "
                        f"Keep up your momentum!"
                    ),
                    category="deadline",
                    link="/learning/roadmap",
                    dedupe_key=f"task-approaching-{task.id}",
                    send_email=True,
                    email_subject="SkillBridge – Upcoming Task Deadline",
                    preference_attr="notify_deadline_approaching",
                )
                task.approaching_email_sent = True
                stats["approaching_sent"] += 1

        db.session.commit()
    return stats


def start_scheduler(app) -> None:
    """Start APScheduler background job once (safe for Flask debug reloader)."""
    global _scheduler
    if _scheduler is not None or not app.config.get("ENABLE_SCHEDULER", True):
        return
    try:
        from apscheduler.schedulers.background import BackgroundScheduler

        interval = max(15, int(app.config.get("REMINDER_CHECK_INTERVAL_MINUTES", 60)))
        _scheduler = BackgroundScheduler(daemon=True)
        _scheduler.add_job(
            func=check_task_deadlines,
            trigger="interval",
            minutes=interval,
            args=[app],
            id="skillbridge_deadline_checker",
            replace_existing=True,
        )
        _scheduler.start()
        logger.info("SkillBridge reminder scheduler started (interval=%d min).", interval)
    except Exception as exc:
        logger.warning("Could not start APScheduler: %s", exc)
