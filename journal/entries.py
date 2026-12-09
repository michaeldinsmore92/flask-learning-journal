"""Every page that shows, adds, changes, or removes a journal entry."""
import datetime
import math

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from peewee import fn

from . import models
from .forms import ConfirmForm, EntryForm
from .models import Entry, EntryTag, Tag
from .text import current_streak, format_minutes, split_tags

bp = Blueprint("entries", __name__)


def _get_entry(slug):
    entry = Entry.get_or_none(Entry.slug == slug)
    if entry is None:
        abort(404)
    return entry


def _page_of(query):
    """Cut a query into pages. Returns the entries plus what the page links need."""
    per_page = current_app.config["ENTRIES_PER_PAGE"]
    total = query.count()
    pages = max(1, math.ceil(total / per_page))
    page = request.args.get("page", 1, type=int)
    page = min(max(page, 1), pages)
    return query.paginate(page, per_page), {"page": page, "pages": pages, "total": total}


def _stats():
    total_minutes = Entry.select(fn.SUM(Entry.minutes)).scalar() or 0
    dates = [row.learned_on for row in Entry.select(Entry.learned_on).distinct()]
    return {
        "entries": Entry.select().count(),
        "time": format_minutes(total_minutes),
        "streak": current_streak(dates),
    }


@bp.route("/entries")
@bp.route("/")  # registered first, so links point to "/"
def index():
    query = Entry.newest_first()
    search = request.args.get("q", "").strip()
    if search:
        query = query.where(
            Entry.title.contains(search)
            | Entry.what_i_learned.contains(search)
            | Entry.resources.contains(search)
        )
    entries, pager = _page_of(query)
    return render_template(
        "entries/index.html",
        entries=entries,
        pager=pager,
        search=search,
        stats=_stats(),
        tags=models.tags_with_counts(),
    )


@bp.route("/tags/<slug>")
def tag(slug):
    tag = Tag.get_or_none(Tag.slug == slug)
    if tag is None:
        abort(404)
    query = Entry.newest_first().join(EntryTag).where(EntryTag.tag == tag)
    entries, pager = _page_of(query)
    return render_template("entries/tag.html", tag=tag, entries=entries, pager=pager)


@bp.route("/entries/<slug>")
def detail(slug):
    return render_template("entries/detail.html", entry=_get_entry(slug))


@bp.route("/entries/new", methods=["GET", "POST"])
@login_required
def new():
    form = EntryForm()
    if form.validate_on_submit():
        with models.db.atomic():
            entry = Entry(author=current_user.id)
            _fill_entry(entry, form)
            entry.save()
            entry.set_tags(split_tags(form.tags.data))
        flash("Saved. Nice work today.")
        return redirect(url_for("entries.detail", slug=entry.slug))
    return render_template("entries/form.html", form=form, entry=None)


@bp.route("/entries/<slug>/edit", methods=["GET", "POST"])
@login_required
def edit(slug):
    entry = _get_entry(slug)
    form = EntryForm(obj=entry)
    if request.method == "GET":
        form.tags.data = entry.tag_names
    if form.validate_on_submit():
        with models.db.atomic():
            _fill_entry(entry, form)
            entry.save()
            entry.set_tags(split_tags(form.tags.data))
        flash("Your changes are saved.")
        return redirect(url_for("entries.detail", slug=entry.slug))
    return render_template("entries/form.html", form=form, entry=entry)


@bp.route("/entries/<slug>/delete", methods=["GET", "POST"])
@login_required
def delete(slug):
    entry = _get_entry(slug)
    form = ConfirmForm()
    if form.validate_on_submit():
        title = entry.title
        with models.db.atomic():
            entry.delete_instance()
            models.remove_unused_tags()
        flash(f'Deleted "{title}".')
        return redirect(url_for("entries.index"))
    return render_template("entries/delete.html", entry=entry, form=form)


@bp.route("/export")
@login_required
def export():
    """Everything in one Markdown file, so your journal is never trapped in here."""
    lines = ["# My Learning Journal", ""]
    for entry in Entry.newest_first():
        lines += [
            f"## {entry.title}",
            "",
            f"- **Date:** {entry.learned_on:%B} {entry.learned_on.day}, {entry.learned_on.year}",
            f"- **Time spent:** {format_minutes(entry.minutes)}",
        ]
        if entry.tag_names:
            lines.append(f"- **Tags:** {entry.tag_names}")
        lines += ["", "### What I learned", "", entry.what_i_learned.strip(), ""]
        if entry.resources.strip():
            lines += ["### Resources to remember", "", entry.resources.strip(), ""]
    filename = f"learning-journal-{datetime.date.today():%Y-%m-%d}.md"
    return Response(
        "\n".join(lines),
        mimetype="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _fill_entry(entry, form):
    entry.title = form.title.data.strip()
    entry.learned_on = form.learned_on.data
    entry.minutes = form.minutes.data
    entry.what_i_learned = form.what_i_learned.data.strip()
    entry.resources = (form.resources.data or "").strip()
