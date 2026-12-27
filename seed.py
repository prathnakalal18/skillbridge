"""Idempotent database seeder for SkillBridge initial taxonomy, roles, resources, and demo accounts."""

import json
from datetime import timedelta
from pathlib import Path

from models import (
    Admin,
    AnalysisHistory,
    JobDescription,
    JobRole,
    LearningResource,
    LearningTask,
    RequiredSkill,
    Resume,
    ResumeSkill,
    SkillCatalogItem,
    SkillCategory,
    SkillGapReport,
    SkillMatch,
    User,
    UserSkillProgress,
    db,
    utcnow,
)
from services.skill_catalog import (
    LEARNING_RESOURCES,
    PREDEFINED_JOB_ROLES,
    SKILL_CATEGORIES,
    SKILL_DEFINITIONS,
)
from services.skill_matcher import match_skills


def seed_database(app):
    """Populate initial SkillBridge catalog, roles, resources, admin & optional demo student."""
    with app.app_context():
        db.create_all()

        # 1. Skill Categories
        cat_map = {}
        for name, desc, icon in SKILL_CATEGORIES:
            cat = SkillCategory.query.filter_by(name=name).first()
            if not cat:
                cat = SkillCategory(name=name, description=desc, icon=icon)
                db.session.add(cat)
                db.session.flush()
            cat_map[name] = cat

        # 2. Skill Catalog Items
        for skill_name, meta in SKILL_DEFINITIONS.items():
            if not SkillCatalogItem.query.filter_by(name=skill_name).first():
                db.session.add(
                    SkillCatalogItem(
                        name=skill_name,
                        category=meta["category"],
                        aliases_json=json.dumps(meta.get("aliases", [])),
                        description=meta.get("description", ""),
                    )
                )

        # 3. Learning Resources
        for skill_name, title, provider, r_type, url, est_hours, difficulty, desc in LEARNING_RESOURCES:
            exists = LearningResource.query.filter_by(skill_name=skill_name, title=title).first()
            if not exists:
                cat_name = SKILL_DEFINITIONS.get(skill_name, {}).get("category", "Tools and Technologies")
                cat_obj = cat_map.get(cat_name)
                db.session.add(
                    LearningResource(
                        skill_name=skill_name,
                        category_id=cat_obj.id if cat_obj else None,
                        title=title,
                        provider=provider,
                        resource_type=r_type,
                        url=url,
                        estimated_hours=est_hours,
                        difficulty=difficulty,
                        description=desc,
                    )
                )

        # 4. Predefined Job Roles & Required Skills
        for role_data in PREDEFINED_JOB_ROLES:
            role = JobRole.query.filter_by(title=role_data["title"]).first()
            if not role:
                role = JobRole(
                    title=role_data["title"],
                    category=role_data["category"],
                    experience_level=role_data["experience_level"],
                    description=role_data["description"],
                    is_active=True,
                )
                db.session.add(role)
                db.session.flush()
                for sk_name, importance in role_data["skills"]:
                    weight = {"High": 3.0, "Medium": 2.0, "Low": 1.0}.get(importance, 2.0)
                    db.session.add(
                        RequiredSkill(
                            job_role_id=role.id,
                            skill_name=sk_name,
                            category=SKILL_DEFINITIONS.get(sk_name, {}).get("category", "Technical Skills"),
                            importance=importance,
                            weight=weight,
                        )
                    )

        # 5. Default Admin account (for demonstration)
        admin_email = "admin@skillbridge.local"
        admin_user = User.query.filter_by(email=admin_email).first()
        if not admin_user:
            admin_user = User(
                full_name="SkillBridge Admin",
                email=admin_email,
                role="admin",
                education_level="Faculty / Admin",
                college_name="SkillBridge Platform",
                current_course="Administration",
                graduation_year="2026",
            )
            admin_user.set_password("Admin@1234")
            db.session.add(admin_user)
            db.session.flush()
            db.session.add(
                Admin(
                    user_id=admin_user.id,
                    department="Platform Administration",
                    access_level="Super Admin",
                )
            )

        # 6. Demo Student Account (clearly marked sample data, REAL skill matcher calculation)
        demo_email = "student@skillbridge.local"
        if not User.query.filter_by(email=demo_email).first():
            demo_user = User(
                full_name="Aarav Sharma",
                email=demo_email,
                role="user",
                education_level="Undergraduate",
                college_name="Demo Institute of Technology",
                current_course="B.Tech Computer Engineering (3rd Year)",
                graduation_year="2027",
                career_interests="Backend Web Development, Python APIs, Cloud Basics",
                preferred_job_roles="Python Developer, Backend Developer, Web Developer",
                bio="Third-year Computer Engineering student building portfolio-ready Python and web applications.",
            )
            demo_user.set_password("Student@1234")
            db.session.add(demo_user)
            db.session.flush()

            # Create a realistic sample resume record (without needing a binary PDF for demo listing)
            sample_resume_text = (
                "Aarav Sharma\nstudent@skillbridge.local | +91 9876543210 | github.com/aarav-demo\n\n"
                "EDUCATION\nB.Tech in Computer Engineering — Demo Institute of Technology (2023 - 2027)\n\n"
                "TECHNICAL SKILLS\nPython, SQL, HTML, CSS, Bootstrap, SQLite, Django, Data Structures, OOP\n\n"
                "PROJECTS\nStudent Attendance Tracker (Python, SQLite, HTML, CSS)\n"
                "College Library Catalog (Django, SQL, Bootstrap)\n\n"
                "CERTIFICATIONS\nPython for Everybody — Online Specialization\n\n"
                "EXPERIENCE\nWeb Development Volunteer — College Coding Club (2025)"
            )
            sample_file = Path(app.config["UPLOAD_FOLDER"]) / "demo_aarav_sharma_resume.txt"
            sample_file.write_text(sample_resume_text, encoding="utf-8")

            resume = Resume(
                user_id=demo_user.id,
                original_filename="Aarav_Sharma_Sample_Resume.pdf",
                stored_filename="demo_aarav_sharma_resume.txt",
                file_type="pdf",
                file_size=len(sample_resume_text.encode("utf-8")),
                raw_text=sample_resume_text,
                candidate_name="Aarav Sharma",
                candidate_email="student@skillbridge.local",
                contact_info="+91 9876543210 | github.com/aarav-demo",
                education_text="B.Tech in Computer Engineering — Demo Institute of Technology (2023 - 2027)",
                projects_text="Student Attendance Tracker (Python, SQLite, HTML, CSS)\nCollege Library Catalog (Django, SQL, Bootstrap)",
                certifications_text="Python for Everybody — Online Specialization",
                experience_text="Web Development Volunteer — College Coding Club (2025)",
                is_reviewed=True,
                extraction_engine="Sample Demonstration Resume",
            )
            db.session.add(resume)
            db.session.flush()

            demo_skills = [
                ("Python", "Programming Languages"),
                ("SQL", "Databases"),
                ("SQLite", "Databases"),
                ("HTML", "Web Technologies"),
                ("CSS", "Web Technologies"),
                ("Bootstrap", "Frameworks"),
                ("Django", "Frameworks"),
                ("Data Structures", "Core CS Concepts"),
                ("OOP", "Core CS Concepts"),
            ]
            for sk_name, cat in demo_skills:
                db.session.add(
                    ResumeSkill(
                        resume_id=resume.id,
                        skill_name=sk_name,
                        category=cat,
                        source="extracted",
                        confidence=1.0,
                    )
                )

            # Run the REAL skill matcher against Python Developer
            py_role = JobRole.query.filter_by(title="Python Developer").first()
            if py_role:
                jd = JobDescription(
                    user_id=demo_user.id,
                    job_role_id=py_role.id,
                    title=py_role.title,
                    company_name="Career Role Template",
                    category=py_role.category,
                    experience_requirements=py_role.experience_level,
                    description_text=py_role.description,
                    input_mode="role",
                )
                db.session.add(jd)
                db.session.flush()

                req_list = []
                for req in py_role.required_skills.all():
                    db.session.add(
                        RequiredSkill(
                            job_description_id=jd.id,
                            skill_name=req.skill_name,
                            category=req.category,
                            importance=req.importance,
                            weight=req.weight,
                        )
                    )
                    req_list.append(
                        {"skill_name": req.skill_name, "category": req.category, "importance": req.importance}
                    )

                res_lookup = {r.skill_name.lower(): r for r in LearningResource.query.all()}
                match_out = match_skills([s[0] for s in demo_skills], req_list, resource_lookup=res_lookup)

                report = SkillGapReport(
                    user_id=demo_user.id,
                    resume_id=resume.id,
                    job_description_id=jd.id,
                    job_role_id=py_role.id,
                    job_title=py_role.title,
                    compatibility_score=match_out["compatibility_score"],
                    total_required=match_out["total_required"],
                    matched_count=match_out["matched_count"],
                    partial_count=match_out["partial_count"],
                    missing_count=match_out["missing_count"],
                    engine_used=match_out["engine_used"],
                    score_explanation=match_out["score_explanation"],
                    summary_text=(
                        f"Demo analysis comparing sample resume against {py_role.title} requirements. "
                        f"Score computed deterministically by the matching engine."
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

                db.session.add(
                    AnalysisHistory(
                        user_id=demo_user.id,
                        report_id=report.id,
                        resume_name=resume.original_filename,
                        job_role_title=py_role.title,
                        compatibility_score=match_out["compatibility_score"],
                        matched_count=match_out["matched_count"],
                        missing_count=match_out["missing_count"],
                    )
                )

                # Seed roadmap tasks for missing & partial skills
                now = utcnow()
                for idx, gap in enumerate(match_out["missing_skills"] + match_out["partial_matches"]):
                    resource = res_lookup.get(gap["required_skill"].lower())
                    status = "In Progress" if idx == 0 else "Not Started"
                    deadline = now + timedelta(days=5 + idx * 4)
                    db.session.add(
                        LearningTask(
                            user_id=demo_user.id,
                            report_id=report.id,
                            resource_id=resource.id if resource else None,
                            skill_name=gap["required_skill"],
                            title=f"Learn {gap['required_skill']} Fundamentals",
                            objective=(
                                f"Bridge your {gap['priority'].lower()}-priority skill gap in "
                                f"{gap['required_skill']} for the {py_role.title} role."
                            ),
                            priority=gap["priority"],
                            resource_title=resource.title if resource else f"{gap['required_skill']} Official Guide",
                            resource_url=resource.url if resource else "https://developer.mozilla.org/",
                            estimated_duration=resource.estimated_hours if resource else "6–10 hours",
                            status=status,
                            deadline=deadline,
                        )
                    )
                    db.session.add(
                        UserSkillProgress(
                            user_id=demo_user.id,
                            skill_name=gap["required_skill"],
                            status="In Progress" if idx == 0 else "Pending",
                            previous_level=20 if gap["match_status"] == "partial" else 0,
                            current_level=45 if idx == 0 else (25 if gap["match_status"] == "partial" else 0),
                        )
                    )

        db.session.commit()
