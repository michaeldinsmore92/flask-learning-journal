"""Logging in and out. Anyone can read the journal; only you can write in it."""
from urllib.parse import urlsplit

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user

from .forms import ConfirmForm, LoginForm
from .models import User

bp = Blueprint("auth", __name__)


def _safe_next(target):
    """Only follow ?next= if it stays on this site.

    Without this check, a link like /login?next=https://evil.example could
    send you somewhere else right after you log in.
    """
    if not target:
        return None
    parts = urlsplit(target)
    if parts.scheme or parts.netloc or not target.startswith("/") or target.startswith("//"):
        return None
    return target


@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.get_or_none(User.username == form.username.data.strip())
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash(f"Welcome back, {user.username}.")
            return redirect(_safe_next(request.args.get("next")) or url_for("entries.index"))
        # Same message either way, so nobody can use this page to guess usernames.
        flash("That username and password don't match. Try again.", "error")
    return render_template("auth/login.html", form=form)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    if ConfirmForm().validate_on_submit():
        logout_user()
        flash("You're logged out. See you next time.")
    return redirect(url_for("entries.index"))
