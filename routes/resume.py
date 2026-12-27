import os
import uuid
from pathlib import Path

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from models import Resume, ResumeSkill, SkillCatalogItem, SkillGapReport, db
from services.resume_parser import extract_text_from_file, parse_resume_structure
from services.skill_catalog import SKILL_DEFINITIONS
from services.skill_extractor import extract_skills_from_text, get_nlp_engine_label
from utils.security import allowed_file

resume_bp = Blueprint("resume", __name__)


@resume_bp.route("/resume", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        file = request.files.get("resume_file")
        if not file or not file.filename:
            flash("Please choose a PDF or DOCX resume file to upload.", "danger")
            return redirect(url_for("resume.upload"))

        if not allowed_file(file.filename, current_app.config["ALLOWED_RESUME_EXTENSIONS"]):
            flash("Unsupported file format. Only PDF and DOCX resumes are allowed.", "danger")
            return redirect(url_for("resume.upload"))

        orig_name = secure_filename(file.filename)
        ext = orig_name.rsplit(".", 1)[1].lower()
        stored_name = f"u{current_user.id}_{uuid.uuid4().hex}.{ext}"
        dest_path = Path(current_app.config["UPLOAD_FOLDER"]) / stored_name
        file.save(dest_path)
        file_size = os.path.getsize(dest_path)

        try:
            raw_text, doc_engine = extract_text_from_file(str(dest_path))
        except Exception as exc:
            if dest_path.exists():
                dest_path.unlink()
            flash(f"Could not extract text from your resume: {exc}", "danger")
            return redirect(url_for("resume.upload"))

        if not raw_text or len(raw_text.strip()) < 20:
            if dest_path.exists():
                dest_path.unlink()
            flash(
                "No readable text was found in this file. Please upload a text-based PDF or DOCX (not a scanned image).",
                "warning",
            )
            return redirect(url_for("resume.upload"))

        parsed = parse_resume_structure(raw_text)
        db_skills = SkillCatalogItem.query.all()
        extracted_skills = extract_skills_from_text(raw_text, db_skills=db_skills)
        nlp_label = get_nlp_engine_label()

        resume = Resume(
            user_id=current_user.id,
            original_filename=orig_name,
            stored_filename=stored_name,
            file_type=ext,
            file_size=file_size,
            raw_text=raw_text[:25000],
            candidate_name=parsed["candidate_name"] or current_user.full_name,
            candidate_email=parsed["candidate_email"] or current_user.email,
            contact_info=parsed["contact_info"],
            education_text=parsed["education_text"],
            projects_text=parsed["projects_text"],
            certifications_text=parsed["certifications_text"],
            experience_text=parsed["experience_text"],
            is_reviewed=False,
            extraction_engine=f"{doc_engine} + {nlp_label}",
        )
        db.session.add(resume)
        db.session.flush()

        for sk in extracted_skills:
            db.session.add(
                ResumeSkill(
                    resume_id=resume.id,
                    skill_name=sk["skill_name"],
                    category=sk["category"],
                    source="extracted",
                    confidence=sk["confidence"],
                )
            )

        db.session.commit()
        flash(
            f"Resume uploaded and analyzed! Extracted {len(extracted_skills)} technical skills. Please review below.",
            "success",
        )
        return redirect(url_for("resume.review", resume_id=resume.id))

    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    return render_template("resume_upload.html", resumes=resumes)


@resume_bp.route("/resume/<int:resume_id>/review", methods=["GET", "POST"])
@login_required
def review(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()

    if request.method == "POST":
        action = request.form.get("action", "save_details")

        if action == "add_skill":
            skill_name = request.form.get("skill_name", "").strip()
            category = request.form.get("category", "Technical Skills").strip()
            if not skill_name:
                flash("Enter a skill name to add.", "warning")
            else:
                exists = ResumeSkill.query.filter(
                    ResumeSkill.resume_id == resume.id,
                    db.func.lower(ResumeSkill.skill_name) == skill_name.lower(),
                ).first()
                if exists:
                    flash(f"'{skill_name}' is already listed on this resume.", "info")
                else:
                    auto_cat = SKILL_DEFINITIONS.get(skill_name, {}).get("category", category)
                    db.session.add(
                        ResumeSkill(
                            resume_id=resume.id,
                            skill_name=skill_name,
                            category=auto_cat,
                            source="manual",
                            confidence=1.0,
                        )
                    )
                    db.session.commit()
                    flash(f"Added skill '{skill_name}'.", "success")
            return redirect(url_for("resume.review", resume_id=resume.id))

        if action == "remove_skill":
            skill_id = request.form.get("skill_id", type=int)
            sk = ResumeSkill.query.filter_by(id=skill_id, resume_id=resume.id).first()
            if sk:
                name = sk.skill_name
                db.session.delete(sk)
                db.session.commit()
                flash(f"Removed skill '{name}'.", "info")
            return redirect(url_for("resume.review", resume_id=resume.id))

        # Save edited resume info & mark reviewed
        resume.candidate_name = request.form.get("candidate_name", "").strip()
        resume.candidate_email = request.form.get("candidate_email", "").strip()
        resume.contact_info = request.form.get("contact_info", "").strip()
        resume.education_text = request.form.get("education_text", "").strip()
        resume.projects_text = request.form.get("projects_text", "").strip()
        resume.certifications_text = request.form.get("certifications_text", "").strip()
        resume.experience_text = request.form.get("experience_text", "").strip()
        resume.is_reviewed = True
        db.session.commit()

        if action == "save_and_analyze":
            return redirect(url_for("analysis.job_analysis", resume_id=resume.id))

        flash("Extracted resume details saved and confirmed.", "success")
        return redirect(url_for("resume.review", resume_id=resume.id))

    grouped_skills = resume.skills_by_category()
    categories = sorted(
        {meta["category"] for meta in SKILL_DEFINITIONS.values()} | {"Technical Skills"}
    )
    return render_template(
        "resume_review.html",
        resume=resume,
        grouped_skills=grouped_skills,
        categories=categories,
        total_skills=resume.skills.count(),
    )


@resume_bp.route("/resume/<int:resume_id>/delete", methods=["POST"])
@login_required
def delete(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()

    # Prevent orphaned reports referencing this resume by deleting dependent reports first
    linked_reports = SkillGapReport.query.filter_by(resume_id=resume.id, user_id=current_user.id).all()
    for rep in linked_reports:
        from models import AnalysisHistory
        AnalysisHistory.query.filter_by(report_id=rep.id).delete()
        db.session.delete(rep)

    # Remove stored file safely
    file_path = Path(current_app.config["UPLOAD_FOLDER"]) / resume.stored_filename
    if file_path.exists():
        try:
            file_path.unlink()
        except OSError:
            pass

    name = resume.original_filename
    db.session.delete(resume)
    db.session.commit()
    flash(f"Deleted resume '{name}'.", "info")
    return redirect(url_for("resume.upload"))
