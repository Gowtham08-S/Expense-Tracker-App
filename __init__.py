"""Application factory for the Expense Tracker."""
import logging
import os

from flask import Flask, render_template
from werkzeug.exceptions import HTTPException

from app import db, repository, routes, services
from app.exceptions import AppError
from app.logging_config import setup_logging
from app.utils import current_month, format_inr, month_label

DEFAULT_SECRET = "dev-secret-change-me"


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", DEFAULT_SECRET),
        DATABASE=os.path.join(app.instance_path, "expenses.db"),
        CSRF_ENABLED=True,
        LOG_TO_FILE=True,
        SEED_DEMO=os.environ.get("SEED_DEMO", "1") == "1",   # sample data when DB is empty
        DEMO_MODE=os.environ.get("DEMO_MODE", "0") == "1",   # shows 'Reset demo data' button
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    logger = setup_logging(app)
    if app.config["SECRET_KEY"] == DEFAULT_SECRET and not app.testing:
        logger.warning("Using the default SECRET_KEY. Set the SECRET_KEY environment variable in production.")

    os.makedirs(os.path.dirname(app.config["DATABASE"]) or ".", exist_ok=True)
    app.teardown_appcontext(db.close_db)
    app.register_blueprint(routes.bp)

    app.jinja_env.filters["inr"] = format_inr
    app.jinja_env.filters["month_label"] = month_label

    @app.context_processor
    def inject_globals():
        return {"csrf_token": routes.csrf_token, "demo_mode": app.config["DEMO_MODE"],
                "this_month": current_month()}

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        return response

    # ---------- error handling: users never see a stack trace ----------
    @app.errorhandler(AppError)
    def handle_app_error(err):
        logger.warning("%s: %s", type(err).__name__, err.message)
        return render_template("error.html", code=err.status, message=err.message), err.status

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return render_template("error.html", code=err.code, message=err.description), err.code

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception("Unhandled error: %s", err)
        return render_template("error.html", code=500,
                               message="Unexpected server error. It has been logged."), 500

    with app.app_context():
        db.init_db()
        if app.config["SEED_DEMO"] and repository.count_expenses() == 0:
            services.seed_demo()

    logger.info("Expense Tracker started")
    return app
