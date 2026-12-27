from flask import Blueprint, flash, redirect, render_template, request, url_for
from utils.security import is_valid_email

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not is_valid_email(email) or not message:
            flash("Please fill in your name, a valid email address, and your message.", "danger")
            return render_template("contact.html", form=request.form)

        # In a production deployment, this could be persisted or forwarded to support email.
        flash(
            f"Thank you, {name}! Your message regarding '{subject or 'General Inquiry'}' has been received.",
            "success",
        )
        return redirect(url_for("main.contact"))

    return render_template("contact.html")


@main_bp.route("/privacy")
def privacy():
    return render_template("legal.html", page="privacy")


@main_bp.route("/terms")
def terms():
    return render_template("legal.html", page="terms")
