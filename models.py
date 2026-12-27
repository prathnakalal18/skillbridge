import json
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


def utcnow():
    """Return timezone-naive UTC datetime for SQLite consistency."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


# 1. Users
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")  # 'user' or 'admin'

    # Academic & Profile fields
    education_level = db.Column(db.String(80), default="Undergraduate")
    college_name = db.Column(db.String(180), default="")
    current_course = db.Column(db.String(120), default="")
    graduation_year = db.Column(db.String(10), default="")
    career_interests = db.Column(db.Text, default="")
    preferred_job_roles = db.Column(db.Text, default="")
    profile_photo = db.Column(db.String(255), default="")
    bio = db.Column(db.Text, default="")

    # Email notification preferences
    notify_task_assigned = db.Column(db.Boolean, default=True)
    notify_deadline_approaching = db.Column(db.Boolean, default=True)
    notify_task_overdue = db.Column(db.Boolean, default=True)
    notify_task_completed = db.Column(db.Boolean, default=True)
    notify_quiz_completed = db.Column(db.Boolean, default=True)
    email_notifications_enabled = db.Column(db.Boolean, default=True)

    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    # Relationships
    resumes = db.relationship("Resume", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    job_descriptions = db.relationship("JobDescription", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    reports = db.relationship("SkillGapReport", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    learning_tasks = db.relationship("LearningTask", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    skill_progress = db.relationship("UserSkillProgress", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    history = db.relationship("AnalysisHistory", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    notifications = db.relationship("Notification", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    admin_profile = db.relationship("Admin", backref="user", uselist=False, cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password, method="pbkdf2:sha256")

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def initials(self) -> str:
        parts = [p for p in self.full_name.strip().split() if p]
        if not parts:
            return "SB"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()


# 14. Admin (metadata & role permissions linked to a User with role='admin')
class Admin(db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    department = db.Column(db.String(100), default="Platform Administration")
    access_level = db.Column(db.String(40), default="Super Admin")
    created_at = db.Column(db.DateTime, default=utcnow)
    last_action_at = db.Column(db.DateTime, nullable=True)


# Helper: Skill Categories & Master Skills (for Admin management)
class SkillCategory(db.Model):
    __tablename__ = "skill_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255), default="")
    icon = db.Column(db.String(50), default="bi-code-slash")
    created_at = db.Column(db.DateTime, default=utcnow)

    resources = db.relationship("LearningResource", backref="category_ref", lazy="dynamic")


class SkillCatalogItem(db.Model):
    __tablename__ = "skill_catalog"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    category = db.Column(db.String(80), default="Technical Skills")
    aliases_json = db.Column(db.Text, default="[]")
    description = db.Column(db.String(255), default="")
    created_at = db.Column(db.DateTime, default=utcnow)

    @property
    def aliases(self):
        try:
            return json.loads(self.aliases_json or "[]")
        except Exception:
            return []


# 2. Resumes
class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False, unique=True)
    file_type = db.Column(db.String(10), nullable=False)  # pdf / docx
    file_size = db.Column(db.Integer, default=0)

    # Extracted structured info
    raw_text = db.Column(db.Text, default="")
    candidate_name = db.Column(db.String(140), default="")
    candidate_email = db.Column(db.String(160), default="")
    contact_info = db.Column(db.String(255), default="")
    education_text = db.Column(db.Text, default="")
    projects_text = db.Column(db.Text, default="")
    certifications_text = db.Column(db.Text, default="")
    experience_text = db.Column(db.Text, default="")
    is_reviewed = db.Column(db.Boolean, default=False)
    extraction_engine = db.Column(db.String(120), default="PyMuPDF / python-docx + NLP")
    uploaded_at = db.Column(db.DateTime, default=utcnow)

    skills = db.relationship("ResumeSkill", backref="resume", lazy="dynamic", cascade="all, delete-orphan")
    reports = db.relationship("SkillGapReport", backref="resume", lazy="dynamic")

    def skills_by_category(self):
        grouped = {}
        for sk in self.skills.order_by(ResumeSkill.category, ResumeSkill.skill_name):
            grouped.setdefault(sk.category, []).append(sk)
        return grouped


# 3. Resume Skills
class ResumeSkill(db.Model):
    __tablename__ = "resume_skills"

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=False, index=True)
    skill_name = db.Column(db.String(100), nullable=False, index=True)
    category = db.Column(db.String(80), default="Technical Skills")
    source = db.Column(db.String(30), default="extracted")  # extracted / manual
    confidence = db.Column(db.Float, default=1.0)


# 4. Job Roles
class JobRole(db.Model):
    __tablename__ = "job_roles"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), unique=True, nullable=False)
    category = db.Column(db.String(80), default="Software Engineering")
    description = db.Column(db.Text, default="")
    experience_level = db.Column(db.String(80), default="Entry Level / Fresher")
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    required_skills = db.relationship(
        "RequiredSkill",
        backref="job_role",
        lazy="dynamic",
        cascade="all, delete-orphan",
        foreign_keys="RequiredSkill.job_role_id",
    )


# 5. Job Descriptions
class JobDescription(db.Model):
    __tablename__ = "job_descriptions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    job_role_id = db.Column(db.Integer, db.ForeignKey("job_roles.id"), nullable=True)
    title = db.Column(db.String(150), nullable=False)
    company_name = db.Column(db.String(140), default="")
    category = db.Column(db.String(80), default="Software Engineering")
    experience_requirements = db.Column(db.String(120), default="")
    description_text = db.Column(db.Text, nullable=False)
    input_mode = db.Column(db.String(20), default="paste")  # 'paste' or 'role'
    created_at = db.Column(db.DateTime, default=utcnow)

    required_skills = db.relationship(
        "RequiredSkill",
        backref="job_description",
        lazy="dynamic",
        cascade="all, delete-orphan",
        foreign_keys="RequiredSkill.job_description_id",
    )
    job_role = db.relationship("JobRole", backref="job_descriptions")


# 6. Required Skills (linked to either a JobRole or a JobDescription)
class RequiredSkill(db.Model):
    __tablename__ = "required_skills"

    id = db.Column(db.Integer, primary_key=True)
    job_role_id = db.Column(db.Integer, db.ForeignKey("job_roles.id"), nullable=True, index=True)
    job_description_id = db.Column(db.Integer, db.ForeignKey("job_descriptions.id"), nullable=True, index=True)
    skill_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(80), default="Technical Skills")
    importance = db.Column(db.String(20), default="Medium")  # High / Medium / Low
    weight = db.Column(db.Float, default=1.0)


# 8. Skill Gap Reports
class SkillGapReport(db.Model):
    __tablename__ = "skill_gap_reports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=False)
    job_description_id = db.Column(db.Integer, db.ForeignKey("job_descriptions.id"), nullable=True)
    job_role_id = db.Column(db.Integer, db.ForeignKey("job_roles.id"), nullable=True)
    job_title = db.Column(db.String(150), nullable=False)

    compatibility_score = db.Column(db.Float, nullable=False, default=0.0)
    total_required = db.Column(db.Integer, default=0)
    matched_count = db.Column(db.Integer, default=0)
    partial_count = db.Column(db.Integer, default=0)
    missing_count = db.Column(db.Integer, default=0)

    engine_used = db.Column(db.String(140), default="TF-IDF + Skill Ontology Semantic Matcher")
    score_explanation = db.Column(db.Text, default="")
    summary_text = db.Column(db.Text, default="")
    pdf_filename = db.Column(db.String(255), default="")
    created_at = db.Column(db.DateTime, default=utcnow)

    matches = db.relationship("SkillMatch", backref="report", lazy="dynamic", cascade="all, delete-orphan")
    job_role = db.relationship("JobRole", backref="reports")
    job_description = db.relationship("JobDescription", backref="reports")


# 7. Skill Matches
class SkillMatch(db.Model):
    __tablename__ = "skill_matches"

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey("skill_gap_reports.id"), nullable=False, index=True)
    required_skill = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(80), default="Technical Skills")
    importance = db.Column(db.String(20), default="Medium")
    match_status = db.Column(db.String(20), nullable=False)  # exact / partial / missing
    matched_resume_skill = db.Column(db.String(100), default="")
    similarity_score = db.Column(db.Float, default=0.0)
    reason = db.Column(db.String(255), default="")
    priority = db.Column(db.String(20), default="Medium")
    recommended_resource_title = db.Column(db.String(180), default="")
    recommended_resource_url = db.Column(db.String(300), default="")


# 9. Learning Resources
class LearningResource(db.Model):
    __tablename__ = "learning_resources"

    id = db.Column(db.Integer, primary_key=True)
    skill_name = db.Column(db.String(100), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("skill_categories.id"), nullable=True)
    title = db.Column(db.String(180), nullable=False)
    provider = db.Column(db.String(100), default="Official Docs / Free Course")
    resource_type = db.Column(db.String(40), default="Documentation")  # Course / Documentation / Video / Practice
    url = db.Column(db.String(300), nullable=False)
    estimated_hours = db.Column(db.String(40), default="6–10 hours")
    difficulty = db.Column(db.String(30), default="Beginner")
    description = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=utcnow)


# 10. Learning Tasks
class LearningTask(db.Model):
    __tablename__ = "learning_tasks"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    report_id = db.Column(db.Integer, db.ForeignKey("skill_gap_reports.id"), nullable=True)
    resource_id = db.Column(db.Integer, db.ForeignKey("learning_resources.id"), nullable=True)

    skill_name = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    objective = db.Column(db.Text, default="")
    priority = db.Column(db.String(20), default="Medium")  # High / Medium / Low
    resource_title = db.Column(db.String(180), default="")
    resource_url = db.Column(db.String(300), default="")
    estimated_duration = db.Column(db.String(50), default="6–10 hours")
    status = db.Column(db.String(30), default="Not Started")  # Not Started / In Progress / Completed
    deadline = db.Column(db.DateTime, nullable=True)

    # Anti-spam reminder flags
    assigned_email_sent = db.Column(db.Boolean, default=False)
    approaching_email_sent = db.Column(db.Boolean, default=False)
    overdue_email_sent = db.Column(db.Boolean, default=False)
    completed_email_sent = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

    resource = db.relationship("LearningResource")
    report = db.relationship("SkillGapReport")


# 11. User Skill Progress
class UserSkillProgress(db.Model):
    __tablename__ = "user_skill_progress"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    skill_name = db.Column(db.String(100), nullable=False, index=True)
    status = db.Column(db.String(30), default="Pending")  # Pending / In Progress / Verified / Completed
    previous_level = db.Column(db.Integer, default=0)  # 0-100
    current_level = db.Column(db.Integer, default=0)   # 0-100
    quiz_score = db.Column(db.Float, nullable=True)
    quiz_passed = db.Column(db.Boolean, default=False)
    verified_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    __table_args__ = (
        db.UniqueConstraint("user_id", "skill_name", name="uq_user_skill_progress"),
    )


# Helper: Quiz Attempt History
class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    skill_name = db.Column(db.String(100), nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    correct_answers = db.Column(db.Integer, nullable=False)
    score_percent = db.Column(db.Float, nullable=False)
    passed = db.Column(db.Boolean, default=False)
    attempted_at = db.Column(db.DateTime, default=utcnow)


# 12. Analysis History
class AnalysisHistory(db.Model):
    __tablename__ = "analysis_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    report_id = db.Column(db.Integer, db.ForeignKey("skill_gap_reports.id"), nullable=False)
    resume_name = db.Column(db.String(255), nullable=False)
    job_role_title = db.Column(db.String(150), nullable=False)
    compatibility_score = db.Column(db.Float, nullable=False)
    matched_count = db.Column(db.Integer, default=0)
    missing_count = db.Column(db.Integer, default=0)
    analyzed_at = db.Column(db.DateTime, default=utcnow)

    report = db.relationship("SkillGapReport")


# 13. Notifications
class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    message = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(40), default="info")  # task / deadline / completed / quiz / analysis / system
    link = db.Column(db.String(255), default="")
    is_read = db.Column(db.Boolean, default=False)
    email_sent = db.Column(db.Boolean, default=False)
    dedupe_key = db.Column(db.String(160), nullable=True, index=True)
    created_at = db.Column(db.DateTime, default=utcnow)
