"""Commands you run in Terminal with `flask --app journal ...`."""
import datetime

import click
from flask import Blueprint

from . import models
from .models import Entry, User
from .text import split_tags

bp = Blueprint("cli", __name__, cli_group=None)


class Username(click.ParamType):
    """Checks the username right away, so Terminal can ask again if it's too short."""

    name = "username"

    def convert(self, value, param, ctx):
        value = value.strip()
        if not 3 <= len(value) <= 40:
            self.fail("Usernames need 3 to 40 characters. Try another one.", param, ctx)
        return value


class Password(click.ParamType):
    name = "password"

    def convert(self, value, param, ctx):
        if len(value) < 8:
            self.fail("Passwords need at least 8 characters. Try a longer one.", param, ctx)
        return value


@bp.cli.command("create-user")
@click.option("--username", prompt="Pick a username", type=Username())
@click.password_option(
    "--password", prompt="Pick a password (at least 8 characters)", type=Password()
)
def create_user(username, password):
    """Create the account you'll log in with."""
    with models.db.connection_context():
        if User.select().where(User.username == username).exists():
            raise click.ClickException(f'There is already a user called "{username}".')
        user = User(username=username)
        user.set_password(password)
        user.save()
    click.echo(f'Done. Log in as "{username}".')


@bp.cli.command("change-password")
@click.option("--username", prompt="Your username", type=Username())
@click.password_option(
    "--password", prompt="Pick a new password (at least 8 characters)", type=Password()
)
def change_password(username, password):
    """Set a new password, in case you forget yours."""
    with models.db.connection_context():
        user = User.get_or_none(User.username == username)
        if user is None:
            raise click.ClickException(f'There is no user called "{username}".')
        user.set_password(password)
        user.save()
    click.echo("Done. Your new password works now.")


SAMPLES = [
    {
        "title": "How Flask blueprints keep an app tidy",
        "days_ago": 0,
        "minutes": 75,
        "tags": "python, flask",
        "what": (
            "A blueprint is a **bundle of related pages**. I split this journal into "
            "two of them:\n\n"
            "- `entries` for reading and writing\n"
            "- `auth` for logging in and out\n\n"
            "Each one gets registered in `create_app()`, and `url_for()` names "
            "start with the blueprint, like `entries.detail`."
        ),
        "resources": "https://flask.palletsprojects.com/en/stable/blueprints/",
    },
    {
        "title": "Many-to-many relationships in Peewee",
        "days_ago": 1,
        "minutes": 60,
        "tags": "python, peewee, sql",
        "what": (
            "One entry can have many tags, and one tag can sit on many entries. "
            "The answer is a **through table** (`EntryTag`) that holds one row for "
            "every pairing.\n\nAdding a unique index on `(entry, tag)` stops the "
            "same tag from landing on an entry twice."
        ),
        "resources": "https://docs.peewee-orm.com/en/latest/peewee/relationships.html",
    },
    {
        "title": "Why delete buttons should never be plain links",
        "days_ago": 2,
        "minutes": 40,
        "tags": "security, flask",
        "what": (
            "A link sends a GET request, and browsers, link previews, and crawlers "
            "all follow links on their own. A delete should be a **POST** with a "
            "CSRF token, behind a page that asks *are you sure?*"
        ),
        "resources": "https://owasp.org/www-community/attacks/csrf",
    },
    {
        "title": "Writing steps people can follow the first time",
        "days_ago": 3,
        "minutes": 90,
        "tags": "technical writing",
        "what": (
            "Three habits that made my guides better:\n\n"
            "1. One action per step.\n"
            "2. End each step with a *you're done when* check.\n"
            "3. Test every step myself on a clean computer before I publish."
        ),
        "resources": "",
    },
    {
        "title": "SQL joins with 75 years of Formula 1 data",
        "days_ago": 5,
        "minutes": 120,
        "tags": "sql, data",
        "what": (
            "An `INNER JOIN` only keeps rows that match on both sides. A `LEFT JOIN` "
            "keeps everything on the left, even with no match. That's how I found "
            "drivers who entered races but never scored a point."
        ),
        "resources": "https://www.sqlite.org/lang_select.html",
    },
    {
        "title": "Color is never enough on its own",
        "days_ago": 6,
        "minutes": 30,
        "tags": "accessibility",
        "what": (
            "WCAG 2.2 says color can't be the only way you show meaning. In this "
            "journal, form errors get a red border **and** a written message **and** "
            "an error summary at the top of the page."
        ),
        "resources": "https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html",
    },
]


@bp.cli.command("seed")
def seed():
    """Add six sample entries so you can see how everything works."""
    with models.db.connection_context():
        user = User.select().order_by(User.id).first()
        if user is None:
            raise click.ClickException(
                "Create your user first:  flask --app journal create-user"
            )
        added = 0
        for sample in SAMPLES:
            if Entry.select().where(Entry.title == sample["title"]).exists():
                continue
            with models.db.atomic():
                entry = Entry(
                    author=user,
                    title=sample["title"],
                    learned_on=datetime.date.today()
                    - datetime.timedelta(days=sample["days_ago"]),
                    minutes=sample["minutes"],
                    what_i_learned=sample["what"],
                    resources=sample["resources"],
                )
                entry.save()
                entry.set_tags(split_tags(sample["tags"]))
            added += 1
    click.echo(f"Added {added} sample entries.")
