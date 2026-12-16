"""ResourceHub local teaching application."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def create_app(test_config=None):
    from flask import Flask, g, render_template, request
    from sqlalchemy.exc import SQLAlchemyError
    from .crypto import load_session_secret
    from .db import initialise_engine, close_db
    from .auth import load_current_user, csrf_token, require_csrf

    app = Flask(__name__, instance_path=str(ROOT / "instance"))
    app.config.from_mapping(
        DATABASE=str(ROOT / "instance" / "resourcehub.db"),
        PRIVATE_DIR=str(ROOT / "private"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=256 * 1024,
        CLOCK=None,
        SECRET_KEY=None,
    )
    if test_config:
        app.config.update(test_config)
    if app.config["SECRET_KEY"] is None:
        app.config["SECRET_KEY"] = load_session_secret(Path(app.config["PRIVATE_DIR"]))
    if not Path(app.config["DATABASE"]).is_file():
        raise RuntimeError("ResourceHub database is missing. Run init_db.py as described in README.md.")
    initialise_engine(app)
    app.teardown_appcontext(close_db)
    app.before_request(load_current_user)
    app.before_request(require_csrf)
    app.jinja_env.globals["csrf_token"] = csrf_token
    from .routes.main import bp as main_bp
    from .routes.accounts import bp as accounts_bp
    from .routes.resources import bp as resources_bp
    from .routes.documents import bp as documents_bp
    from .routes.loans import bp as loans_bp
    for bp in (main_bp, accounts_bp, resources_bp, documents_bp, loans_bp):
        app.register_blueprint(bp)

    @app.after_request
    def response_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        # Do not create a second database session while handling a DB failure.
        db = g.get("db")
        if db is not None:
            db.rollback()
        g.current_user = None
        # Do not log SQL parameters, which can contain sensitive information.
        app.logger.error("Database operation failed: %s", type(error).__name__)
        return render_template("error.html", message="The operation could not be completed."), 500

    for code, message in {
        400: "The request is invalid.", 403: "You are not authorised to perform this operation.",
        404: "The requested record is unavailable.", 405: "This operation is not supported.",
        409: "The requested change conflicts with current application state.",
        413: "The submitted data is too large.", 500: "The operation could not be completed.",
        503: "The requested information is temporarily unavailable.",
    }.items():
        def handler(error, code=code, message=message):
            return render_template("error.html", message=message), code
        app.register_error_handler(code, handler)
    return app
