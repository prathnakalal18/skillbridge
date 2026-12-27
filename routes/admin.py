import json
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user

from models import (
    Admin,
    JobRole,
    LearningResource,
    RequiredSkill,
    Resume,
    SkillCatalogItem,
    SkillCategory,
    SkillGapReport,
    User,
    db,
    utcnow,
)
from utils.security import admin_required, is_valid_email

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not is_valid_email(email) or not password:
            flash("Enter administrator email and password.", "danger")
            return render_template("admin_login.html")

        user = User.query.filter_by(email=email, role="admin").first()
        if not user or not user.check_password(password):
            flash("Invalid administrator credentials.", "danger")
            return render_template("admin_login.html")

        user.last_login = utcnow()
        if user.admin_profile:
            user.admin_profile.last_action_at = utcnow()
        db.session.commit()
        login_user(user)
        flash("Signed in to SkillBridge Admin Panel.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin_login.html")


@admin_bp.route("/")
@admin_required
def dashboard():
    total_users = User.query.filter_by(role="user").count()
    total_resumes = Resume.query.count()
    total_analyses = SkillGapReport.query.count()
    total_roles = JobRole.query.count()
    total_skills = SkillCatalogItem.query.count()
    total_resources = LearningResource.query.count()

    recent_reports = SkillGapReport.query.order_by(SkillGapReport.created_at.desc()).limit(8).all()
    recent_users = User.query.filter_by(role="user").order_by(User.created_at.desc()).limit(6).all()

    # Role popularity stats for Chart.js
    role_counts = {}
    for rep in SkillGapReport.query.all():
        role_counts[rep.job_title] = role_counts.get(rep.job_title, 0) + 1
    sorted_roles = sorted(role_counts.items(), key=lambda x: x[1], reverse=True)[:6]

    # Category distribution for Chart.js
    cat_counts = {}
    for sk in SkillCatalogItem.query.all():
        cat_counts[sk.category] = cat_counts.get(sk.category, 0) + 1

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_resumes=total_resumes,
        total_analyses=total_analyses,
        total_roles=total_roles,
        total_skills=total_skills,
        total_resources=total_resources,
        recent_reports=recent_reports,
        recent_users=recent_users,
        role_labels=[r[0] for r in sorted_roles],
        role_values=[r[1] for r in sorted_roles],
        cat_labels=list(cat_counts.keys()),
        cat_values=list(cat_counts.values()),
    )


@admin_bp.route("/users", methods=["GET", "POST"])
@admin_required
def manage_users():
    if request.method == "POST":
        action = request.form.get("action")
        user_id = request.form.get("user_id", type=int)
        target = db.session.get(User, user_id)
        if not target or target.id == current_user.id:
            flash("Cannot modify that user.", "warning")
            return redirect(url_for("admin.manage_users"))

        if action == "toggle_active":
            target.is_active = not target.is_active
            db.session.commit()
            flash(f"Updated status for {target.full_name} ({'Active' if target.is_active else 'Inactive'}).", "success")
        elif action == "delete" and not target.is_admin:
            db.session.delete(target)
            db.session.commit()
            flash(f"Deleted user '{target.email}'.", "info")
        return redirect(url_for("admin.manage_users"))

    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin_users.html", users=users)


@admin_bp.route("/roles", methods=["GET", "POST"])
@admin_required
def manage_roles():
    if request.method == "POST":
        action = request.form.get("action")

        if action == "create":
            title = request.form.get("title", "").strip()
            category = request.form.get("category", "Software Engineering").strip()
            exp_level = request.form.get("experience_level", "Entry Level / Fresher").strip()
            desc = request.form.get("description", "").strip()
            skills_raw = request.form.get("skills_raw", "").strip()

            if not title:
                flash("Job role title is required.", "danger")
            elif JobRole.query.filter_by(title=title).first():
                flash(f"Job role '{title}' already exists.", "warning")
            else:
                role = JobRole(
                    title=title,
                    category=category,
                    experience_level=exp_level,
                    description=desc or f"Career role template for {title}.",
                )
                db.session.add(role)
                db.session.flush()
                for token in [t.strip() for t in skills_raw.split(",") if t.strip()]:
                    db.session.add(
                        RequiredSkill(
                            job_role_id=role.id,
                            skill_name=token,
                            category="Technical Skills",
                            importance="High",
                            weight=3.0,
                        )
                    )
                db.session.commit()
                flash(f"Created job role '{title}'.", "success")

        elif action == "add_skill":
            role_id = request.form.get("role_id", type=int)
            skill_name = request.form.get("skill_name", "").strip()
            importance = request.form.get("importance", "Medium")
            role = db.session.get(JobRole, role_id)
            if role and skill_name:
                weight = {"High": 3.0, "Medium": 2.0, "Low": 1.0}.get(importance, 2.0)
                db.session.add(
                    RequiredSkill(
                        job_role_id=role.id,
                        skill_name=skill_name,
                        category="Technical Skills",
                        importance=importance,
                        weight=weight,
                    )
                )
                db.session.commit()
                flash(f"Added '{skill_name}' to {role.title}.", "success")

        elif action == "remove_skill":
            req_id = request.form.get("req_id", type=int)
            req = db.session.get(RequiredSkill, req_id)
            if req and req.job_role_id:
                db.session.delete(req)
                db.session.commit()
                flash("Removed required skill from role.", "info")

        elif action == "delete_role":
            role_id = request.form.get("role_id", type=int)
            role = db.session.get(JobRole, role_id)
            if role:
                db.session.delete(role)
                db.session.commit()
                flash(f"Deleted job role '{role.title}'.", "info")

        return redirect(url_for("admin.manage_roles"))

    roles = JobRole.query.order_by(JobRole.title).all()
    return render_template("admin_roles.html", roles=roles)


@admin_bp.route("/skills", methods=["GET", "POST"])
@admin_required
def manage_skills():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "create":
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "Technical Skills").strip()
            aliases_raw = request.form.get("aliases", "").strip()
            description = request.form.get("description", "").strip()
            if not name:
                flash("Skill name is required.", "danger")
            elif SkillCatalogItem.query.filter_by(name=name).first():
                flash(f"Skill '{name}' already exists.", "warning")
            else:
                aliases = [a.strip() for a in aliases_raw.split(",") if a.strip()]
                db.session.add(
                    SkillCatalogItem(
                        name=name,
                        category=category,
                        aliases_json=json.dumps(aliases),
                        description=description,
                    )
                )
                db.session.commit()
                flash(f"Added skill '{name}' to the catalog.", "success")
        elif action == "delete":
            sk_id = request.form.get("skill_id", type=int)
            sk = db.session.get(SkillCatalogItem, sk_id)
            if sk:
                db.session.delete(sk)
                db.session.commit()
                flash(f"Removed skill '{sk.name}'.", "info")
        return redirect(url_for("admin.manage_skills"))

    skills = SkillCatalogItem.query.order_by(SkillCatalogItem.category, SkillCatalogItem.name).all()
    categories = SkillCategory.query.order_by(SkillCategory.name).all()
    return render_template("admin_skills.html", skills=skills, categories=categories)


@admin_bp.route("/resources", methods=["GET", "POST"])
@admin_required
def manage_resources():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "create":
            skill_name = request.form.get("skill_name", "").strip()
            title = request.form.get("title", "").strip()
            provider = request.form.get("provider", "").strip()
            r_type = request.form.get("resource_type", "Documentation").strip()
            url = request.form.get("url", "").strip()
            est = request.form.get("estimated_hours", "6–10 hours").strip()
            difficulty = request.form.get("difficulty", "Beginner").strip()
            desc = request.form.get("description", "").strip()
            if not skill_name or not title or not url:
                flash("Skill name, title, and URL are required.", "danger")
            else:
                db.session.add(
                    LearningResource(
                        skill_name=skill_name,
                        title=title,
                        provider=provider or "External Resource",
                        resource_type=r_type,
                        url=url,
                        estimated_hours=est,
                        difficulty=difficulty,
                        description=desc,
                    )
                )
                db.session.commit()
                flash(f"Added learning resource '{title}'.", "success")
        elif action == "delete":
            res_id = request.form.get("resource_id", type=int)
            res = db.session.get(LearningResource, res_id)
            if res:
                db.session.delete(res)
                db.session.commit()
                flash("Removed learning resource.", "info")
        return redirect(url_for("admin.manage_resources"))

    resources = LearningResource.query.order_by(LearningResource.skill_name, LearningResource.title).all()
    return render_template("admin_resources.html", resources=resources)


@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def manage_categories():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "create":
            name = request.form.get("name", "").strip()
            description = request.form.get("description", "").strip()
            icon = request.form.get("icon", "bi-code-slash").strip()
            if not name:
                flash("Category name is required.", "danger")
            elif SkillCategory.query.filter_by(name=name).first():
                flash(f"Category '{name}' already exists.", "warning")
            else:
                db.session.add(SkillCategory(name=name, description=description, icon=icon))
                db.session.commit()
                flash(f"Added category '{name}'.", "success")
        elif action == "delete":
            cat_id = request.form.get("category_id", type=int)
            cat = db.session.get(SkillCategory, cat_id)
            if cat:
                db.session.delete(cat)
                db.session.commit()
                flash(f"Deleted category '{cat.name}'.", "info")
        return redirect(url_for("admin.manage_categories"))

    categories = SkillCategory.query.order_by(SkillCategory.name).all()
    return render_template("admin_categories.html", categories=categories)
