"""Small text helpers: web addresses, Markdown, time spent, and streaks."""
import datetime
import re
import unicodedata

from markdown_it import MarkdownIt
from markupsafe import Markup

# Raw HTML is turned off, so anything typed as <script> shows up as plain
# text instead of running. Markdown-it also refuses javascript: links.
_markdown = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable(
    ["table", "strikethrough", "linkify"]
)


def render_markdown(text):
    return Markup(_markdown.render(text or ""))


def slugify(text):
    """'Ó Ceallaigh & SQL Joins!' becomes 'o-ceallaigh-sql-joins'."""
    text = unicodedata.normalize("NFKD", text or "")
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")[:100].strip("-")


def split_tags(raw):
    """Turn 'Python, flask,  python ' into ['python', 'flask']."""
    names = []
    for piece in (raw or "").split(","):
        name = " ".join(piece.split()).lower()
        if name and slugify(name) and name not in names:
            names.append(name[:40])
    return names


def format_minutes(minutes):
    """90 becomes '1 hour 30 minutes'."""
    minutes = int(minutes or 0)
    hours, mins = divmod(minutes, 60)
    parts = []
    if hours:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if mins or not hours:
        parts.append(f"{mins} minute{'s' if mins != 1 else ''}")
    return " ".join(parts)


def current_streak(dates, today=None):
    """How many days in a row you've learned something.

    The streak still counts if your last entry was yesterday, because today
    isn't over yet.
    """
    today = today or datetime.date.today()
    days = set(dates)
    if today in days:
        day = today
    elif today - datetime.timedelta(days=1) in days:
        day = today - datetime.timedelta(days=1)
    else:
        return 0
    streak = 0
    while day in days:
        streak += 1
        day -= datetime.timedelta(days=1)
    return streak
