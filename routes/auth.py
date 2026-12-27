from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from models import User, db, utcnow
from services.email_service import create_notification, send_skillbridge_email
from utils.security import is_safe_redirect_url, is_valid_email, validate_password_strength

auth_bp = Blueprint("auth", __name__)


def _get_serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="skillbridge-password-reset")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        education_level = request.form.get("education_level", "Undergraduate").strip()
        college_name = request.form.get("college_name", "").strip()
        current_course = request.form.get("current_course", "").strip()
        graduation_year = request.form.get("graduation_year", "").strip()

        errors = []
        if len(full_name) < 2:
            errors.append("Please enter your full name.")
        if not is_valid_email(email):
            errors.append("Please enter a valid email address.")
        elif User.query.filter_by(email=email).first():
            errors.append("An account with this email address already exists.")
        ok_pw, pw_msg = validate_password_strength(password)
        if not ok_pw:
            errors.append(pw_msg)
        if password != confirm_password:
            errors.append("Passwords do not match.")
        if not college_name:
            errors.append("Please enter your college or institution name.")
        if not current_course:
            errors.append("Please enter your current course or branch.")
        if graduation_year and (not graduation_year.isdigit() or not (2000 <= int(graduation_year) <= 2035)):
            errors.append("Please enter a valid graduation year (e.g., 2027).")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("register.html", form=request.form)

        user = User(
            full_name=full_name,
            email=email,
            role="user",
            education_level=education_level,
            college_name=college_name,
            current_course=current_course,
            graduation_year=graduation_year,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        create_notification(
            user=user,
            title="Welcome to SkillBridge!",
            message=(
                "Your account is ready. Upload your resume to extract your skills, "
                "compare against target roles, and build your personalized learning roadmap."
            ),
            category="system",
            link="/resume",
            dedupe_key=f"welcome-{user.id}",
        )

        login_user(user)
        flash("Account created successfully! Welcome to SkillBridge.", "success")
        return redirect(url_for("dashboard.home"))

    return render_template("register.html", form={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard") if current_user.is_admin else url_for("dashboard.home"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        if not is_valid_email(email) or not password:
            flash("Please provide both your email address and password.", "danger")
            return render_template("login.html", email=email)

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Invalid email or password. Please try again.", "danger")
            return render_template("login.html", email=email)

        if not user.is_active:
            flash("Your account has been deactivated. Contact the administrator.", "warning")
            return render_template("login.html", email=email)

        user.last_login = utcnow()
        db.session.commit()
        login_user(user, remember=remember)

        next_url = request.args.get("next", "")
        if is_safe_redirect_url(next_url):
            return redirect(next_url)
        if user.is_admin:
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("dashboard.home"))

    return render_template("login.html", email="")


@auth_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    logout_user()
    flash("You have been signed out safely.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    demo_reset_url = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        if not is_valid_email(email):
            flash("Please enter a valid email address.", "danger")
            return render_template("forgot_password.html")

        user = User.query.filter_by(email=email).first()
        if user:
            token = _get_serializer().dumps(user.email)
            reset_url = url_for("auth.reset_password", token=token, _external=True)
            send_skillbridge_email(
                recipient=user.email,
                subject="SkillBridge – Password Reset Request",
                body=(
                    f"Hello {user.full_name},\n\n"
                    f"We received a request to reset your SkillBridge password. "
                    f"Use the link below (valid for 1 hour):\n{reset_url}\n\n"
                    f"If you did not request this, you can safely ignore this email."
                ),
            )
            if current_app.config.get("MAIL_SUPPRESS_SEND", True):
                demo_reset_url = url_for("auth.reset_password", token=token)

        flash(
            "If an account exists for that email, a password reset link has been sent.",
            "info",
        )
    return render_template("forgot_password.html", demo_reset_url=demo_reset_url)


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    serializer = _get_serializer()
    try:
        email = serializer.loads(token, max_age=3600)
    except SignatureExpired:
        flash("This password reset link has expired. Please request a new one.", "danger")
        return redirect(url_for("auth.forgot_password"))
    except BadSignature:
        flash("Invalid password reset link.", "danger")
        return redirect(url_for("auth.forgot_password"))

    user = User.query.filter_by(email=email).first()
    if not user:
        flash("Account not found for this reset token.", "danger")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        ok_pw, pw_msg = validate_password_strength(password)
        if not ok_pw:
            flash(pw_msg, "danger")
            return render_template("reset_password.html", token=token)
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("reset_password.html", token=token)

        user.set_password(password)
        db.session.commit()
        flash("Your password has been updated. Please sign in with your new password.", "success")
        return redirect(url_for("auth.login"))

    return render_template("reset_password.html", token=token)
