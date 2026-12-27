import logging
import os

from flask import Flask, abort, render_template, request
from flask_login import LoginManager, current_user

from config import Config
from models import Notification, User, db
from routes.admin import admin_bp
from routes.analysis import analysis_bp
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.jobs import jobs_bp
from routes.learning import learning_bp
from routes.main import main_bp
from seed import seed_database
from services.email_service import mail
from services.scheduler_service import start_scheduler
from utils.security import generate_csrf_token, safe_external_url, validate_csrf_token

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def create_app(config_class=Config, start_bg_scheduler: bool = True) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Extensions
    db.init_app(app)
    mail.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access your SkillBridge workspace."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(resume_bp_import())
    app.register_blueprint(analysis_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(learning_bp)
    app.register_blueprint(admin_bp)

    # CSRF check on state-changing requests
    @app.before_request
    def csrf_protect():
        if app.config.get("WTF_CSRF_ENABLED", True) and request.method in ("POST", "PUT", "DELETE", "PATCH"):
            if not validate_csrf_token():
                abort(400, description="Invalid or missing CSRF token. Please refresh and try again.")

    # Security response headers
    @app.after_request
    def set_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    # Global template helpers
    @app.context_processor
    def inject_globals():
        unread_count = 0
        if current_user.is_authenticated:
            unread_count = Notification.query.filter_by(
                user_id=current_user.id, is_read=False
            ).count()
        return {
            "csrf_token": generate_csrf_token,
            "unread_notifications": unread_count,
            "safe_external_url": safe_external_url,
            "app_name": "SkillBridge",
            "app_tagline": "Analyze Your Skills. Discover Your Potential. Build Your Future.",
        }

    # Custom error pages
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def file_too_large(e):
        return render_template("errors/500.html", message="Uploaded file exceeds the 10 MB size limit."), 413

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # Initialize database & seed sample/catalog records
    seed_database(app)

    # Start background reminder scheduler (avoid duplicate start in Werkzeug reloader child)
    if start_bg_scheduler and (not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true"):
        start_scheduler(app)

    return app


def resume_bp_import():
    from routes.resume import resume_bp
    return resume_bp


if __name__ == "__main__":
    application = create_app()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    application.run(host=host, port=port, debug=debug)
