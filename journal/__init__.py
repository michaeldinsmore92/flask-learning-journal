"""The Learning Journal: write down what you learn, one day at a time.

Start it from the project folder with:

    flask --app journal run --port 8000
"""
import os
import secrets
from pathlib import Path

from flask import Flask, render_template
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from . import models
from .forms import ConfirmForm
from .text import format_minutes, render_markdown

__version__ = "2.0.0"

login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    instance = Path(app.instance_path)
    instance.mkdir(parents=True, exist_ok=True)

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("JOURNAL_SECRET_KEY") or _secret_key(instance),
        DATABASE=os.environ.get("JOURNAL_DATABASE") or str(instance / "journal.db"),
        ENTRIES_PER_PAGE=10,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        REMEMBER_COOKIE_HTTPONLY=True,
        REMEMBER_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    models.init_db(app.config["DATABASE"])

    @app.before_request
    def _open_db():
        models.db.connect(reuse_if_open=True)

    @app.teardown_request
    def _close_db(_exc):
        if not models.db.is_closed():
            models.db.close()

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Log in first, and I'll take you right there."

    csrf.init_app(app)

    from . import auth, cli, entries

    app.register_blueprint(entries.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(cli.bp)

    app.jinja_env.filters["markdown"] = render_markdown
    app.jinja_env.filters["minutes"] = format_minutes

    @app.context_processor
    def _everywhere():
        # The log out button lives in the header, so every page needs its token.
        return {"logout_form": ConfirmForm(), "version": __version__}

    @app.after_request
    def _security_headers(response):
        # No outside scripts, styles, or frames. The whole app runs on zero JavaScript.
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; form-action 'self'; "
            "frame-ancestors 'none'; base-uri 'self'",
        )
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        return response

    @app.errorhandler(404)
    def _not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def _server_error(_error):
        return render_template("errors/500.html"), 500

    return app


@login_manager.user_loader
def _load_user(user_id):
    return models.User.get_or_none(models.User.id == int(user_id))


def _secret_key(instance):
    """Make a random secret key the first time, then keep using it.

    It lives in the instance folder, which never goes into Git, so it stays
    on your computer.
    """
    key_file = instance / "secret_key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
        key_file.chmod(0o600)
    return key_file.read_text().strip()
