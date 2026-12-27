from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from models import LearningTask, QuizAttempt, UserSkillProgress, db, utcnow
from services.email_service import create_notification
from services.scheduler_service import check_task_deadlines
from services.skill_catalog import get_quiz_for_skill, is_custom_quiz

learning_bp = Blueprint("learning", __name__)


@learning_bp.route("/learning/roadmap")
@login_required
def roadmap():
    status_filter = request.args.get("status", "all")
    priority_filter = request.args.get("priority", "all")

    query = LearningTask.query.filter_by(user_id=current_user.id)
    if status_filter in ("Not Started", "In Progress", "Completed"):
        query = query.filter_by(status=status_filter)
    if priority_filter in ("High", "Medium", "Low"):
        query = query.filter_by(priority=priority_filter)

    all_tasks = LearningTask.query.filter_by(user_id=current_user.id).all()
    tasks = query.order_by(LearningTask.created_at.desc()).all()

    priority_rank = {"High": 0, "Medium": 1, "Low": 2}
    tasks.sort(key=lambda t: (t.status == "Completed", priority_rank.get(t.priority, 3), t.created_at))

    summary = {
        "total": len(all_tasks),
        "not_started": sum(1 for t in all_tasks if t.status == "Not Started"),
        "in_progress": sum(1 for t in all_tasks if t.status == "In Progress"),
        "completed": sum(1 for t in all_tasks if t.status == "Completed"),
    }
    return render_template(
        "learning_roadmap.html",
        tasks=tasks,
        summary=summary,
        status_filter=status_filter,
        priority_filter=priority_filter,
        now=utcnow(),
    )


@learning_bp.route("/learning/task/<int:task_id>/status", methods=["POST"])
@login_required
def update_task_status(task_id):
    task = LearningTask.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    new_status = request.form.get("status", "").strip()
    if new_status not in ("Not Started", "In Progress", "Completed"):
        flash("Invalid task status.", "danger")
        return redirect(url_for("learning.roadmap"))

    task.status = new_status
    prog = UserSkillProgress.query.filter_by(user_id=current_user.id, skill_name=task.skill_name).first()
    if not prog:
        prog = UserSkillProgress(user_id=current_user.id, skill_name=task.skill_name, previous_level=0, current_level=0)
        db.session.add(prog)

    if new_status == "In Progress":
        prog.previous_level = prog.current_level
        prog.current_level = max(prog.current_level, 45)
        if prog.status not in ("Completed", "Verified"):
            prog.status = "In Progress"
        flash(f"Started learning '{task.skill_name}'. Keep going!", "info")

    elif new_status == "Completed":
        task.completed_at = utcnow()
        prog.previous_level = prog.current_level
        prog.current_level = max(prog.current_level, 85 if not prog.quiz_passed else 100)
        prog.status = "Verified" if prog.quiz_passed else "Completed"

        if not task.completed_email_sent:
            create_notification(
                user=current_user,
                title=f"Learning Task Completed: {task.skill_name}",
                message=(
                    f"Congratulations! You completed '{task.title}'. "
                    f"Take the Skill Verification Quiz to earn a Verified badge for {task.skill_name}."
                ),
                category="completed",
                link=f"/learning/quiz/{task.skill_name}",
                dedupe_key=f"task-completed-{task.id}",
                send_email=True,
                email_subject=f"SkillBridge – Task Completed: {task.skill_name}",
                preference_attr="notify_task_completed",
            )
            task.completed_email_sent = True
        flash(f"Marked '{task.title}' as Completed! Try the verification quiz next.", "success")
    else:
        prog.status = "Pending"
        flash(f"Updated '{task.title}' to Not Started.", "info")

    db.session.commit()
    return redirect(request.referrer or url_for("learning.roadmap"))


@learning_bp.route("/learning/task/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = LearningTask.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    title = task.title
    db.session.delete(task)
    db.session.commit()
    flash(f"Removed task '{title}'.", "info")
    return redirect(url_for("learning.roadmap"))


@learning_bp.route("/learning/progress")
@login_required
def progress_tracker():
    records = (
        UserSkillProgress.query.filter_by(user_id=current_user.id)
        .order_by(UserSkillProgress.updated_at.desc())
        .all()
    )
    attempts = (
        QuizAttempt.query.filter_by(user_id=current_user.id)
        .order_by(QuizAttempt.attempted_at.desc())
        .limit(15)
        .all()
    )

    total = len(records)
    completed = sum(1 for r in records if r.status in ("Completed", "Verified"))
    verified = sum(1 for r in records if r.quiz_passed)
    in_progress = sum(1 for r in records if r.status == "In Progress")
    pending = sum(1 for r in records if r.status == "Pending")
    overall_pct = round(sum(r.current_level for r in records) / total, 1) if total > 0 else 0.0

    # Sync any roadmap task skills not yet in UserSkillProgress
    task_skills = {t.skill_name for t in LearningTask.query.filter_by(user_id=current_user.id).all()}
    existing_skills = {r.skill_name for r in records}
    missing_sync = task_skills - existing_skills
    if missing_sync:
        for sk in missing_sync:
            p = UserSkillProgress(user_id=current_user.id, skill_name=sk, status="Pending", previous_level=0, current_level=0)
            db.session.add(p)
        db.session.commit()
        return redirect(url_for("learning.progress_tracker"))

    return render_template(
        "progress_tracker.html",
        records=records,
        attempts=attempts,
        overall_pct=overall_pct,
        completed=completed,
        verified=verified,
        in_progress=in_progress,
        pending=pending,
    )


@learning_bp.route("/learning/quiz/<path:skill_name>", methods=["GET", "POST"])
@login_required
def skill_quiz(skill_name):
    questions = get_quiz_for_skill(skill_name)
    has_dedicated_bank = is_custom_quiz(skill_name)

    if request.method == "POST":
        total = len(questions)
        correct = 0
        detailed_feedback = []

        for idx, q in enumerate(questions):
            chosen_raw = request.form.get(f"q_{idx}")
            chosen = int(chosen_raw) if chosen_raw and chosen_raw.isdigit() else -1
            is_right = chosen == q["answer"]
            if is_right:
                correct += 1
            detailed_feedback.append(
                {
                    "question": q["question"],
                    "chosen": q["options"][chosen] if 0 <= chosen < len(q["options"]) else "Not answered",
                    "correct_answer": q["options"][q["answer"]],
                    "is_right": is_right,
                    "explanation": q["explanation"],
                }
            )

        score_pct = round((correct / total) * 100, 1) if total else 0.0
        passed = score_pct >= 70.0

        attempt = QuizAttempt(
            user_id=current_user.id,
            skill_name=skill_name,
            total_questions=total,
            correct_answers=correct,
            score_percent=score_pct,
            passed=passed,
        )
        db.session.add(attempt)

        prog = UserSkillProgress.query.filter_by(user_id=current_user.id, skill_name=skill_name).first()
        if not prog:
            prog = UserSkillProgress(user_id=current_user.id, skill_name=skill_name, previous_level=0, current_level=0)
            db.session.add(prog)

        prog.previous_level = prog.current_level
        prog.quiz_score = score_pct
        if passed:
            prog.quiz_passed = True
            prog.status = "Verified"
            prog.current_level = 100
            prog.verified_at = utcnow()
            # Also mark matching learning tasks completed
            for t in LearningTask.query.filter(
                LearningTask.user_id == current_user.id,
                db.func.lower(LearningTask.skill_name) == skill_name.lower(),
            ).all():
                t.status = "Completed"
                t.completed_at = utcnow()
        else:
            prog.current_level = max(prog.current_level, 50)
            if prog.status == "Pending":
                prog.status = "In Progress"

        db.session.commit()

        create_notification(
            user=current_user,
            title=f"Quiz {'Passed' if passed else 'Attempted'}: {skill_name}",
            message=(
                f"You scored {score_pct:.0f}% ({correct}/{total}) on the {skill_name} verification quiz. "
                + ("Your skill is now marked Verified!" if passed else "Review the feedback and try again (70% to pass).")
            ),
            category="quiz",
            link="/learning/progress",
            dedupe_key=f"quiz-attempt-{attempt.id}",
            send_email=True,
            email_subject=f"SkillBridge – Verification Quiz Result: {skill_name}",
            preference_attr="notify_quiz_completed",
        )

        return render_template(
            "quiz.html",
            skill_name=skill_name,
            questions=questions,
            has_dedicated_bank=has_dedicated_bank,
            submitted=True,
            score_pct=score_pct,
            correct=correct,
            total=total,
            passed=passed,
            feedback=detailed_feedback,
        )

    return render_template(
        "quiz.html",
        skill_name=skill_name,
        questions=questions,
        has_dedicated_bank=has_dedicated_bank,
        submitted=False,
    )


@learning_bp.route("/learning/check-reminders", methods=["POST"])
@login_required
def run_reminder_check():
    from flask import current_app
    stats = check_task_deadlines(current_app._get_current_object())
    flash(
        f"Reminder check complete: {stats['approaching_sent']} upcoming and {stats['overdue_sent']} overdue alert(s) processed.",
        "info",
    )
    return redirect(url_for("learning.roadmap"))
