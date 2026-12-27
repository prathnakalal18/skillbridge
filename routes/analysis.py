from datetime import timedelta
from pathlib import Path

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import current_user, login_required

from models import (
    AnalysisHistory,
    JobDescription,
    JobRole,
    LearningResource,
    LearningTask,
    RequiredSkill,
    Resume,
    SkillCatalogItem,
    SkillGapReport,
    SkillMatch,
    UserSkillProgress,
    db,
    utcnow,
)
from services.email_service import create_notification
from services.report_generator import generate_skill_gap_pdf
from services.skill_extractor import (
    extract_experience_hint,
    extract_skills_from_text,
    parse_manual_skill_list,
)
from services.skill_matcher import IMPORTANCE_WEIGHTS, match_skills

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/analysis", methods=["GET", "POST"])
@login_required
def job_analysis():
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    roles = JobRole.query.filter_by(is_active=True).order_by(JobRole.title).all()
    selected_resume_id = request.args.get("resume_id", type=int) or (resumes[0].id if resumes else None)
    selected_role_id = request.args.get("role_id", type=int)

    if request.method == "POST":
        resume_id = request.form.get("resume_id", type=int)
        input_mode = request.form.get("input_mode", "role")

        resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first()
        if not resume:
            flash("Please upload and select a valid resume before running analysis.", "danger")
            return redirect(url_for("resume.upload"))

        resume_skill_names = [s.skill_name for s in resume.skills.all()]
        if not resume_skill_names:
            flash("This resume has no extracted skills yet. Please review and add skills first.", "warning")
            return redirect(url_for("resume.review", resume_id=resume.id))

        db_skills = SkillCatalogItem.query.all()
        req_skills_payload = []
        job_role_obj = None

        if input_mode == "role":
            role_id = request.form.get("job_role_id", type=int)
            job_role_obj = JobRole.query.filter_by(id=role_id, is_active=True).first()
            if not job_role_obj:
                flash("Please select a valid target job role.", "danger")
                return redirect(url_for("analysis.job_analysis", resume_id=resume.id))

            job_title = job_role_obj.title
            company_name = request.form.get("company_name", "").strip() or "Career Role Template"
            category = job_role_obj.category
            exp_req = job_role_obj.experience_level
            desc_text = job_role_obj.description

            for sk in job_role_obj.required_skills.all():
                req_skills_payload.append(
                    {
                        "skill_name": sk.skill_name,
                        "category": sk.category,
                        "importance": sk.importance,
                    }
                )
        else:
            job_title = request.form.get("job_title", "").strip()
            company_name = request.form.get("company_name", "").strip()
            category = request.form.get("category", "Software Engineering").strip()
            desc_text = request.form.get("job_description", "").strip()
            manual_skills_raw = request.form.get("required_skills", "").strip()
            exp_req = request.form.get("experience_requirements", "").strip() or extract_experience_hint(desc_text)

            if not job_title:
                flash("Please enter a Job Title.", "danger")
                return redirect(url_for("analysis.job_analysis", resume_id=resume.id))
            if not desc_text and not manual_skills_raw:
                flash("Please paste a Job Description or enter Required Skills.", "danger")
                return redirect(url_for("analysis.job_analysis", resume_id=resume.id))

            # Extract required skills via NLP from JD + merge explicit user list
            jd_extracted = extract_skills_from_text(desc_text, db_skills=db_skills)
            manual_parsed = parse_manual_skill_list(manual_skills_raw, db_skills=db_skills)

            combined = {}
            for sk in manual_parsed:
                combined[sk["skill_name"].lower()] = {
                    "skill_name": sk["skill_name"],
                    "category": sk["category"],
                    "importance": "High",
                }
            for sk in jd_extracted:
                key = sk["skill_name"].lower()
                if key not in combined:
                    combined[key] = {
                        "skill_name": sk["skill_name"],
                        "category": sk["category"],
                        "importance": "Medium",
                    }
            req_skills_payload = list(combined.values())

            if not req_skills_payload:
                flash(
                    "No technical skills could be detected from the job description. "
                    "Please list key required skills explicitly in the Required Skills field.",
                    "warning",
                )
                return redirect(url_for("analysis.job_analysis", resume_id=resume.id))

        # Persist JobDescription & RequiredSkill rows
        jd = JobDescription(
            user_id=current_user.id,
            job_role_id=job_role_obj.id if job_role_obj else None,
            title=job_title,
            company_name=company_name,
            category=category,
            experience_requirements=exp_req,
            description_text=desc_text or f"Role requirements for {job_title}",
            input_mode=input_mode,
        )
        db.session.add(jd)
        db.session.flush()

        for item in req_skills_payload:
            db.session.add(
                RequiredSkill(
                    job_description_id=jd.id,
                    skill_name=item["skill_name"],
                    category=item["category"],
                    importance=item["importance"],
                    weight=IMPORTANCE_WEIGHTS.get(item["importance"], 2.0),
                )
            )

        # Execute real AI/NLP skill matching engine
        res_lookup = {r.skill_name.lower(): r for r in LearningResource.query.all()}
        match_out = match_skills(resume_skill_names, req_skills_payload, resource_lookup=res_lookup)

        report = SkillGapReport(
            user_id=current_user.id,
            resume_id=resume.id,
            job_description_id=jd.id,
            job_role_id=job_role_obj.id if job_role_obj else None,
            job_title=job_title,
            compatibility_score=match_out["compatibility_score"],
            total_required=match_out["total_required"],
            matched_count=match_out["matched_count"],
            partial_count=match_out["partial_count"],
            missing_count=match_out["missing_count"],
            engine_used=match_out["engine_used"],
            score_explanation=match_out["score_explanation"],
            summary_text=(
                f"Analyzed {resume.original_filename} against {job_title}: "
                f"{match_out['matched_count']} exact matches, "
                f"{match_out['partial_count']} partial matches, and "
                f"{match_out['missing_count']} missing skills."
            ),
        )
        db.session.add(report)
        db.session.flush()

        for m in match_out["all_results"]:
            db.session.add(
                SkillMatch(
                    report_id=report.id,
                    required_skill=m["required_skill"],
                    category=m["category"],
                    importance=m["importance"],
                    match_status=m["match_status"],
                    matched_resume_skill=m["matched_resume_skill"],
                    similarity_score=m["similarity_score"],
                    reason=m["reason"],
                    priority=m["priority"],
                    recommended_resource_title=m["recommended_resource_title"],
                    recommended_resource_url=m["recommended_resource_url"],
                )
            )

        # Add chronological history record
        db.session.add(
            AnalysisHistory(
                user_id=current_user.id,
                report_id=report.id,
                resume_name=resume.original_filename,
                job_role_title=job_title,
                compatibility_score=match_out["compatibility_score"],
                matched_count=match_out["matched_count"],
                missing_count=match_out["missing_count"],
            )
        )

        db.session.commit()

        create_notification(
            user=current_user,
            title=f"Analysis Ready: {job_title}",
            message=(
                f"Compatibility score: {match_out['compatibility_score']:.1f}% "
                f"({match_out['matched_count']} matched, {match_out['missing_count']} missing)."
            ),
            category="analysis",
            link=f"/reports/{report.id}",
            dedupe_key=f"report-ready-{report.id}",
        )

        flash(
            f"Skill gap analysis complete! Compatibility Score for {job_title}: {match_out['compatibility_score']:.1f}%",
            "success",
        )
        return redirect(url_for("analysis.view_report", report_id=report.id))

    return render_template(
        "job_analysis.html",
        resumes=resumes,
        roles=roles,
        selected_resume_id=selected_resume_id,
        selected_role_id=selected_role_id,
    )


@analysis_bp.route("/reports/latest")
@login_required
def latest_report():
    rep = (
        SkillGapReport.query.filter_by(user_id=current_user.id)
        .order_by(SkillGapReport.created_at.desc())
        .first()
    )
    if not rep:
        flash("No skill gap reports yet. Run your first analysis to generate one!", "info")
        return redirect(url_for("analysis.job_analysis"))
    return redirect(url_for("analysis.view_report", report_id=rep.id))


@analysis_bp.route("/reports/<int:report_id>")
@login_required
def view_report(report_id):
    report = SkillGapReport.query.filter_by(id=report_id, user_id=current_user.id).first_or_404()
    matches = report.matches.all()

    priority_rank = {"High": 0, "Medium": 1, "Low": 2}
    exact_matches = [m for m in matches if m.match_status == "exact"]
    partial_matches = [m for m in matches if m.match_status == "partial"]
    missing_skills = sorted(
        [m for m in matches if m.match_status == "missing"],
        key=lambda x: (priority_rank.get(x.priority, 3), x.required_skill),
    )

    # Category-wise breakdown for Bar Chart
    cat_stats = {}
    for m in matches:
        c = cat_stats.setdefault(m.category, {"matched": 0, "partial": 0, "missing": 0})
        if m.match_status == "exact":
            c["matched"] += 1
        elif m.match_status == "partial":
            c["partial"] += 1
        else:
            c["missing"] += 1

    all_reports = (
        SkillGapReport.query.filter_by(user_id=current_user.id)
        .order_by(SkillGapReport.created_at.desc())
        .limit(10)
        .all()
    )

    return render_template(
        "skill_report.html",
        report=report,
        matches=matches,
        exact_matches=exact_matches,
        partial_matches=partial_matches,
        missing_skills=missing_skills,
        cat_stats=cat_stats,
        all_reports=all_reports,
    )


@analysis_bp.route("/reports/<int:report_id>/download")
@login_required
def download_report(report_id):
    report = SkillGapReport.query.filter_by(id=report_id, user_id=current_user.id).first_or_404()
    matches = report.matches.all()

    filename = f"SkillBridge_Report_{report.id}_{current_user.id}.pdf"
    pdf_path = Path(current_app.config["REPORT_FOLDER"]) / filename
    generate_skill_gap_pdf(report, current_user, report.resume, matches, str(pdf_path))

    report.pdf_filename = filename
    db.session.commit()

    safe_title = "".join(c if c.isalnum() else "_" for c in report.job_title)[:40]
    return send_file(
        str(pdf_path),
        as_attachment=True,
        download_name=f"SkillBridge_{safe_title}_Report.pdf",
        mimetype="application/pdf",
    )


@analysis_bp.route("/reports/<int:report_id>/generate-roadmap", methods=["POST"])
@login_required
def generate_roadmap(report_id):
    report = SkillGapReport.query.filter_by(id=report_id, user_id=current_user.id).first_or_404()
    gaps = report.matches.filter(SkillMatch.match_status.in_(["missing", "partial"])).all()

    if not gaps:
        flash("No missing or partial skills found — you already matched every requirement!", "success")
        return redirect(url_for("analysis.view_report", report_id=report.id))

    res_lookup = {r.skill_name.lower(): r for r in LearningResource.query.all()}
    now = utcnow()
    created_count = 0

    priority_days = {"High": 7, "Medium": 12, "Low": 18}

    for gap in gaps:
        exists = LearningTask.query.filter(
            LearningTask.user_id == current_user.id,
            db.func.lower(LearningTask.skill_name) == gap.required_skill.lower(),
            LearningTask.status != "Completed",
        ).first()
        if exists:
            continue

        resource = res_lookup.get(gap.required_skill.lower())
        days = priority_days.get(gap.priority, 10)
        task = LearningTask(
            user_id=current_user.id,
            report_id=report.id,
            resource_id=resource.id if resource else None,
            skill_name=gap.required_skill,
            title=f"Learn {gap.required_skill} Fundamentals",
            objective=(
                f"Build practical proficiency in {gap.required_skill} to raise your "
                f"readiness for {report.job_title} ({gap.priority} priority)."
            ),
            priority=gap.priority,
            resource_title=resource.title if resource else (gap.recommended_resource_title or f"{gap.required_skill} Guide"),
            resource_url=resource.url if resource else (gap.recommended_resource_url or "https://developer.mozilla.org/"),
            estimated_duration=resource.estimated_hours if resource else "6–10 hours",
            status="Not Started",
            deadline=now + timedelta(days=days),
        )
        db.session.add(task)
        db.session.flush()

        # Sync UserSkillProgress record
        prog = UserSkillProgress.query.filter_by(user_id=current_user.id, skill_name=gap.required_skill).first()
        if not prog:
            prog = UserSkillProgress(
                user_id=current_user.id,
                skill_name=gap.required_skill,
                status="Pending",
                previous_level=20 if gap.match_status == "partial" else 0,
                current_level=30 if gap.match_status == "partial" else 0,
            )
            db.session.add(prog)

        create_notification(
            user=current_user,
            title=f"New Learning Task Assigned: {gap.required_skill}",
            message=(
                f"Added '{task.title}' to your roadmap (Priority: {gap.priority}, "
                f"Target date: {task.deadline.strftime('%d %b %Y')})."
            ),
            category="task",
            link="/learning/roadmap",
            dedupe_key=f"task-assigned-{task.id}",
            send_email=True,
            email_subject=f"SkillBridge – New Learning Task: {gap.required_skill}",
            preference_attr="notify_task_assigned",
        )
        task.assigned_email_sent = True
        created_count += 1

    db.session.commit()

    if created_count > 0:
        flash(f"Added {created_count} new skill-building task(s) to your Learning Roadmap!", "success")
    else:
        flash("All identified gaps are already active in your Learning Roadmap.", "info")
    return redirect(url_for("learning.roadmap"))
