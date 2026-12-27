from flask import Blueprint, render_template, request
from flask_login import current_user, login_required

from models import JobRole, LearningResource, Resume
from services.job_recommender import recommend_job_roles

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/jobs/recommendations")
@login_required
def recommendations():
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    selected_resume_id = request.args.get("resume_id", type=int) or (resumes[0].id if resumes else None)
    selected_resume = next((r for r in resumes if r.id == selected_resume_id), None)

    recs = []
    resume_skills = []
    if selected_resume:
        resume_skills = [s.skill_name for s in selected_resume.skills.order_by("skill_name")]
        roles = JobRole.query.filter_by(is_active=True).all()
        res_lookup = {r.skill_name.lower(): r for r in LearningResource.query.all()}
        recs = recommend_job_roles(resume_skills, roles, resource_lookup=res_lookup)

    return render_template(
        "job_recommendations.html",
        resumes=resumes,
        selected_resume=selected_resume,
        resume_skills=resume_skills,
        recommendations=recs,
    )
