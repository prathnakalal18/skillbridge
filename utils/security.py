import os
import re
import secrets
from functools import wraps
from urllib.parse import urlparse

from flask import abort, flash, redirect, request, session, url_for
from flask_login import current_user


def generate_csrf_token() -> str:
    """Create or retrieve a per-session CSRF token."""
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_urlsafe(32)
    return session["_csrf_token"]


def validate_csrf_token() -> bool:
    """Validate CSRF token from form field or X-CSRFToken header."""
    expected = session.get("_csrf_token")
    if not expected:
        return False
    submitted = request.form.get("csrf_token") or request.headers.get("X-CSRFToken")
    return bool(submitted) and secrets.compare_digest(expected, submitted)


def admin_required(view):
    """Decorator enforcing strict role-based access control for admin routes."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please sign in with an administrator account.", "warning")
            return redirect(url_for("admin.login", next=request.path))
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def is_safe_redirect_url(target: str) -> bool:
    """Prevent open redirect attacks."""
    if not target:
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == "" and target.startswith("/")


def allowed_file(filename: str, allowed_extensions: set[str]) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def is_valid_email(email: str) -> bool:
    if not email:
        return False
    pattern = r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password rules with clear feedback."""
    if not password or len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password):
        return False, "Password must include at least one letter."
    if not re.search(r"\d", password):
        return False, "Password must include at least one number."
    return True, ""


def safe_external_url(url: str) -> str:
    """Allow only http/https external links."""
    if not url:
        return "#"
    parsed = urlparse(url.strip())
    if parsed.scheme in ("http", "https") and parsed.netloc:
        return url.strip()
    return "#"
