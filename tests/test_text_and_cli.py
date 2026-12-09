"""The small helpers, plus the Terminal commands."""
import datetime

from journal.models import Entry, User
from journal.text import current_streak, format_minutes, slugify, split_tags


def test_slugify_handles_irish_spelling_and_symbols():
    assert slugify("Ó Ceallaigh & SQL Joins!") == "o-ceallaigh-sql-joins"
    assert slugify("   ") == ""


def test_split_tags_cleans_up_and_skips_repeats():
    assert split_tags("Python, flask,  python , ,SQL") == ["python", "flask", "sql"]


def test_format_minutes_reads_naturally():
    assert format_minutes(1) == "1 minute"
    assert format_minutes(45) == "45 minutes"
    assert format_minutes(60) == "1 hour"
    assert format_minutes(135) == "2 hours 15 minutes"


def test_streak_counts_days_in_a_row():
    today = datetime.date(2026, 12, 8)
    day = datetime.timedelta(days=1)
    assert current_streak([today, today - day, today - 2 * day], today) == 3
    assert current_streak([today - day, today - 2 * day], today) == 2  # today isn't over yet
    assert current_streak([today - 3 * day], today) == 0


def test_create_user_command(app):
    runner = app.test_cli_runner()
    result = runner.invoke(args=["create-user", "--username", "mikey", "--password", "longenough"])
    assert result.exit_code == 0
    assert User.get(User.username == "mikey").check_password("longenough")


def test_create_user_refuses_short_passwords(app):
    runner = app.test_cli_runner()
    result = runner.invoke(args=["create-user", "--username", "mikey", "--password", "short"])
    assert result.exit_code != 0
    assert "at least 8 characters" in result.output


def test_change_password_command(app):
    runner = app.test_cli_runner()
    runner.invoke(args=["create-user", "--username", "mikey", "--password", "longenough"])
    result = runner.invoke(args=["change-password", "--username", "mikey", "--password", "brand-new-pass"])
    assert result.exit_code == 0
    assert User.get(User.username == "mikey").check_password("brand-new-pass")
    missing = runner.invoke(args=["change-password", "--username", "ghost", "--password", "brand-new-pass"])
    assert "There is no user" in missing.output


def test_seed_needs_a_user_then_adds_six_entries_once(app):
    runner = app.test_cli_runner()
    assert "Create your user first" in runner.invoke(args=["seed"]).output
    runner.invoke(args=["create-user", "--username", "mikey", "--password", "longenough"])
    assert "Added 6 sample entries." in runner.invoke(args=["seed"]).output
    assert "Added 0 sample entries." in runner.invoke(args=["seed"]).output
    assert Entry.select().count() == 6
