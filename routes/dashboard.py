import os
import uuid
from pathlib import Path

from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from models import (
    AnalysisHistory,
    JobRole,
    LearningResource,
    LearningTask,
    Notification,
    Resume,
    SkillGapReport,
    UserSkillProgress,
    db,
)
from services.job_recommender import recommend_job_roles
from utils.security import allowed_file, validate_password_strength

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def home():
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    reports = (
        SkillGapReport.query.filter_by(user_id=current_user.id)
        .order_by(SkillGapReport.created_at.desc())
        .all()
    )
    tasks = LearningTask.query.filter_by(user_id=current_user.id).all()
    pending_tasks = [t for t in tasks if t.status != "Completed"]
    completed_tasks = [t for t in tasks if t.status == "Completed"]
    notifications = (
        Notification.query.filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(5)
        .all()
    )

    latest_report = reports[0] if reports else None
    avg_score = round(sum(r.compatibility_score for r in reports) / len(reports), 1) if reports else 0.0
    matched_skills_total = latest_report.matched_count if latest_report else 0
    missing_skills_total = latest_report.missing_count if latest_report else 0

    # Recommended roles based on latest resume skills
    recommended_roles = []
    if resumes:
        latest_skills = [s.skill_name for s in resumes[0].skills.all()]
        roles = JobRole.query.filter_by(is_active=True).all()
        res_lookup = {r.skill_name.lower(): r for r in LearningResource.query.all()}
        recommended_roles = recommend_job_roles(latest_skills, roles, resource_lookup=res_lookup)[:4]

    # Chart data: Skill Progress overview & Compatibility history trend
    progress_records = UserSkillProgress.query.filter_by(user_id=current_user.id).all()
    progress_summary = {
        "completed": sum(1 for p in progress_records if p.status in ("Completed", "Verified")),
        "in_progress": sum(1 for p in progress_records if p.status == "In Progress"),
        "pending": sum(1 for p in progress_records if p.status == "Pending"),
    }
    trend_reports = list(reversed(reports[:8]))
    score_trend_labels = [r.created_at.strftime("%d %b") + f" ({r.job_title[:12]})" for r in trend_reports]
    score_trend_values = [r.compatibility_score for r in trend_reports]

    stats = {
        "total_resumes": len(resumes),
        "avg_score": avg_score,
        "matched_skills": matched_skills_total,
        "missing_skills": missing_skills_total,
        "tasks_completed": len(completed_tasks),
        "tasks_total": len(tasks),
    }

    return render_template(
        "dashboard.html",
        stats=stats,
        latest_report=latest_report,
        recent_reports=reports[:5],
        pending_tasks=pending_tasks[:5],
        notifications=notifications,
        recommended_roles=recommended_roles,
        progress_summary=progress_summary,
        score_trend_labels=score_trend_labels,
        score_trend_values=score_trend_values,
    )


@dashboard_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        if len(full_name) < 2:
            flash("Full name must be at least 2 characters.", "danger")
            return redirect(url_for("dashboard.profile"))

        current_user.full_name = full_name
        current_user.education_level = request.form.get("education_level", "Undergraduate").strip()
        current_user.college_name = request.form.get("college_name", "").strip()
        current_user.current_course = request.form.get("current_course", "").strip()
        current_user.graduation_year = request.form.get("graduation_year", "").strip()
        current_user.career_interests = request.form.get("career_interests", "").strip()
        current_user.preferred_job_roles = request.form.get("preferred_job_roles", "").strip()
        current_user.bio = request.form.get("bio", "").strip()

        # Optional profile photo upload
        photo = request.files.get("profile_photo")
        if photo and photo.filename:
            if not allowed_file(photo.filename, current_app.config["ALLOWED_IMAGE_EXTENSIONS"]):
                flash("Profile photo must be PNG, JPG, JPEG, or WEBP.", "danger")
                return redirect(url_for("dashboard.profile"))
            ext = secure_filename(photo.filename).rsplit(".", 1)[1].lower()
            filename = f"user_{current_user.id}_{uuid.uuid4().hex[:8]}.{ext}"
            dest = Path(current_app.config["PROFILE_UPLOAD_FOLDER"]) / filename
            photo.save(dest)
            current_user.profile_photo = f"images/avatars/{filename}"

        db.session.commit()
        flash("Your profile has been updated.", "success")
        return redirect(url_for("dashboard.profile"))

    resumes_count = Resume.query.filter_by(user_id=current_user.id).count()
    reports_count = SkillGapReport.query.filter_by(user_id=current_user.id).count()
    verified_count = UserSkillProgress.query.filter_by(user_id=current_user.id, quiz_passed=True).count()
    return render_template(
        "profile.html",
        resumes_count=resumes_count,
        reports_count=reports_count,
        verified_count=verified_count,
    )


@dashboard_bp.route("/history")
@login_required
def history():
    records = (
        AnalysisHistory.query.filter_by(user_id=current_user.id)
        .order_by(AnalysisHistory.analyzed_at.desc())
        .all()
    )
    return render_template("history.html", records=records)


@dashboard_bp.route("/notifications")
@login_required
def notifications():
    items = (
        Notification.query.filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    return render_template("notifications.html", notifications=items)


@dashboard_bp.route("/notifications/mark-read", methods=["POST"])
@login_required
def mark_notifications_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"ok": True})
    flash("All notifications marked as read.", "success")
    return redirect(url_for("dashboard.notifications"))


@dashboard_bp.route("/notifications/<int:notif_id>/read", methods=["POST"])
@login_required
def mark_single_notification_read(notif_id):
    notif = Notification.query.filter_by(id=notif_id, user_id=current_user.id).first_or_404()
    notif.is_read = True
    db.session.commit()
    return redirect(notif.link or url_for("dashboard.notifications"))


@dashboard_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        action = request.form.get("action")

        if action == "password":
            curr_pw = request.form.get("current_password", "")
            new_pw = request.form.get("new_password", "")
            confirm_pw = request.form.get("confirm_password", "")
            if not current_user.check_password(curr_pw):
                flash("Your current password is incorrect.", "danger")
                return redirect(url_for("dashboard.settings"))
            ok, msg = validate_password_strength(new_pw)
            if not ok:
                flash(msg, "danger")
                return redirect(url_for("dashboard.settings"))
            if new_pw != confirm_pw:
                flash("New passwords do not match.", "danger")
                return redirect(url_for("dashboard.settings"))
            current_user.set_password(new_pw)
            db.session.commit()
            flash("Password updated successfully.", "success")
            return redirect(url_for("dashboard.settings"))

        if action == "notifications":
            current_user.email_notifications_enabled = bool(request.form.get("email_notifications_enabled"))
            current_user.notify_task_assigned = bool(request.form.get("notify_task_assigned"))
            current_user.notify_deadline_approaching = bool(request.form.get("notify_deadline_approaching"))
            current_user.notify_task_overdue = bool(request.form.get("notify_task_overdue"))
            current_user.notify_task_completed = bool(request.form.get("notify_task_completed"))
            current_user.notify_quiz_completed = bool(request.form.get("notify_quiz_completed"))
            db.session.commit()
            flash("Email notification preferences saved.", "success")
            return redirect(url_for("dashboard.settings"))

        if action == "delete_account":
            confirm_email = request.form.get("confirm_email", "").strip().lower()
            if confirm_email != current_user.email:
                flash("Email confirmation did not match. Account was not deleted.", "danger")
                return redirect(url_for("dashboard.settings"))
            from flask_login import logout_user
            user_to_delete = current_user._get_current_object()
            logout_user()
            db.session.delete(user_to_delete)
            db.session.commit()
            flash("Your account and all associated data have been permanently removed.", "info")
            return redirect(url_for("main.index"))

    return render_template("settings.html")
