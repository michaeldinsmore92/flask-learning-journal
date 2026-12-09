"""Shared test setup. Every test gets its own brand-new database."""
import datetime

import pytest

from journal import create_app, models
from journal.models import Entry, User
from journal.text import split_tags

PASSWORD = "correct-horse-battery"


@pytest.fixture
def app(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.db"),
            "SECRET_KEY": "test-only-secret",
            "WTF_CSRF_ENABLED": False,
            "ENTRIES_PER_PAGE": 3,
        }
    )
    with app.app_context():
        models.db.connect(reuse_if_open=True)
        yield app
        models.db.close()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user(app):
    user = User(username="skipper")
    user.set_password(PASSWORD)
    user.save()
    return user


@pytest.fixture
def logged_in(client, user):
    client.post("/login", data={"username": "skipper", "password": PASSWORD})
    return client


@pytest.fixture
def make_entry(user):
    """Make an entry straight in the database, skipping the form."""

    def _make(title="Learning Flask", days_ago=0, minutes=30, text="Routes!", tags=""):
        entry = Entry(
            author=user,
            title=title,
            learned_on=datetime.date.today() - datetime.timedelta(days=days_ago),
            minutes=minutes,
            what_i_learned=text,
        )
        entry.save()
        entry.set_tags(split_tags(tags))
        return entry

    return _make


def entry_form(**changes):
    data = {
        "title": "Peewee joins",
        "learned_on": datetime.date.today().isoformat(),
        "minutes": "45",
        "what_i_learned": "A **join** links two tables.",
        "resources": "https://docs.peewee-orm.com",
        "tags": "Python, SQL",
    }
    data.update(changes)
    return data
