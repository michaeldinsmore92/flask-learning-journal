"""Reading, writing, editing, deleting, tags, search, and export."""
import datetime

from journal.models import Entry, Tag

from .conftest import entry_form


def test_home_page_shows_a_friendly_empty_state(client):
    page = client.get("/").get_data(as_text=True)
    assert "No entries yet. What did you learn today?" in page


def test_anyone_can_read_but_writing_needs_a_login(client, make_entry):
    make_entry(title="Public reading")
    assert client.get("/entries/public-reading").status_code == 200
    response = client.get("/entries/new")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_create_an_entry(logged_in):
    response = logged_in.post("/entries/new", data=entry_form())
    assert response.status_code == 302
    entry = Entry.get(Entry.title == "Peewee joins")
    assert entry.slug == "peewee-joins"
    assert entry.minutes == 45
    assert entry.tag_names == "python, sql"


def test_entry_page_renders_markdown(logged_in):
    logged_in.post("/entries/new", data=entry_form())
    page = logged_in.get("/entries/peewee-joins").get_data(as_text=True)
    assert "<strong>join</strong>" in page
    assert '<a href="https://docs.peewee-orm.com">' in page
    assert "45 minutes" in page


def test_form_errors_are_listed_and_explained(logged_in):
    future = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
    response = logged_in.post(
        "/entries/new",
        data=entry_form(title="", learned_on=future, minutes="0", what_i_learned=""),
    )
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Please fix these 4 things" in page
    assert "Give your entry a title." in page
    assert "That date is in the future." in page
    assert "Use a number from 1 to 1440." in page
    assert 'aria-invalid="true"' in page
    assert Entry.select().count() == 0


def test_letters_in_the_minutes_box_get_a_clear_message(logged_in):
    page = logged_in.post("/entries/new", data=entry_form(minutes="an hour")).get_data(as_text=True)
    assert "Use a whole number, like 45." in page
    assert Entry.select().count() == 0


def test_two_entries_with_the_same_title_get_different_addresses(logged_in):
    logged_in.post("/entries/new", data=entry_form())
    logged_in.post("/entries/new", data=entry_form())
    slugs = sorted(entry.slug for entry in Entry.select())
    assert slugs == ["peewee-joins", "peewee-joins-2"]


def test_edit_an_entry_and_its_tags(logged_in, make_entry):
    make_entry(title="Old title", tags="flask, old-tag")
    page = logged_in.get("/entries/old-title/edit").get_data(as_text=True)
    assert 'value="flask, old-tag"' in page
    logged_in.post("/entries/old-title/edit", data=entry_form(title="New title", tags="flask"))
    entry = Entry.get(Entry.slug == "old-title")  # the address stays the same
    assert entry.title == "New title"
    assert entry.tag_names == "flask"
    assert Tag.get_or_none(Tag.slug == "old-tag") is None  # unused tags clean up


def test_delete_asks_first_and_only_deletes_on_post(logged_in, make_entry):
    make_entry(title="Delete me")
    page = logged_in.get("/entries/delete-me/delete").get_data(as_text=True)
    assert "Yes, delete it" in page
    assert Entry.select().count() == 1  # just looking doesn't delete anything
    logged_in.post("/entries/delete-me/delete")
    assert Entry.select().count() == 0


def test_tag_page_lists_only_that_tag(client, make_entry):
    make_entry(title="Flask one", tags="flask")
    make_entry(title="SQL one", tags="sql")
    page = client.get("/tags/flask").get_data(as_text=True)
    assert "Flask one" in page
    assert "SQL one" not in page


def test_search_finds_words_in_the_body(client, make_entry):
    make_entry(title="Monday", text="Learned about blueprints")
    make_entry(title="Tuesday", text="Learned about joins")
    page = client.get("/?q=blueprints").get_data(as_text=True)
    assert "Monday" in page
    assert "Tuesday" not in page
    assert "1 entry matches" in page


def test_pages_hold_three_entries_in_tests(client, make_entry):
    for number in range(7):
        make_entry(title=f"Entry {number}", days_ago=number)
    first = client.get("/").get_data(as_text=True)
    third = client.get("/?page=3").get_data(as_text=True)
    assert "Entry 0" in first and "Entry 3" not in first
    assert "Page 3 of 3" in third and "Entry 6" in third
    assert client.get("/?page=99").status_code == 200  # too far just shows the last page


def test_progress_panel_adds_up_time_and_streak(client, make_entry):
    make_entry(title="A", days_ago=0, minutes=60)
    make_entry(title="B", days_ago=1, minutes=30)
    make_entry(title="C", days_ago=4, minutes=15)
    page = client.get("/").get_data(as_text=True)
    assert "1 hour 45 minutes" in page
    assert "2 days" in page


def test_export_downloads_markdown(logged_in, make_entry):
    make_entry(title="Exported", tags="backup")
    response = logged_in.get("/export")
    assert response.mimetype == "text/markdown"
    assert "attachment" in response.headers["Content-Disposition"]
    body = response.get_data(as_text=True)
    assert "## Exported" in body
    assert "- **Tags:** backup" in body


def test_missing_pages_get_a_friendly_404(client):
    response = client.get("/entries/not-a-real-entry")
    assert response.status_code == 404
    assert "That page isn't here" in response.get_data(as_text=True)
