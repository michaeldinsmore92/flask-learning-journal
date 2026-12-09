"""Logging in, and the protections that keep the journal safe."""
from journal import create_app
from journal.models import Entry

from .conftest import PASSWORD, entry_form


def test_wrong_password_gets_the_same_message_as_a_wrong_username(client, user):
    bad_password = client.post("/login", data={"username": "skipper", "password": "nope"})
    bad_name = client.post("/login", data={"username": "nobody", "password": "nope"})
    message = "That username and password don&#39;t match."
    assert message in bad_password.get_data(as_text=True)
    assert message in bad_name.get_data(as_text=True)


def test_log_in_and_out(client, user):
    response = client.post("/login", data={"username": "skipper", "password": PASSWORD})
    assert response.status_code == 302
    assert client.get("/entries/new").status_code == 200
    client.post("/logout")
    assert client.get("/entries/new").status_code == 302


def test_login_never_redirects_to_another_site(client, user):
    data = {"username": "skipper", "password": PASSWORD}
    for target in ["https://evil.example", "//evil.example", "javascript:alert(1)"]:
        response = client.post(f"/login?next={target}", data=data)
        assert response.headers["Location"] == "/"
        client.post("/logout")


def test_html_and_script_tags_are_shown_as_text(logged_in):
    logged_in.post(
        "/entries/new",
        data=entry_form(what_i_learned="<script>alert('hi')</script> [click](javascript:alert(1))"),
    )
    page = logged_in.get("/entries/peewee-joins").get_data(as_text=True)
    assert "<script>alert" not in page
    assert "&lt;script&gt;" in page
    assert 'href="javascript:' not in page


def test_security_headers_on_every_page(client):
    headers = client.get("/").headers
    assert "default-src 'self'" in headers["Content-Security-Policy"]
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "DENY"


def test_forms_without_a_csrf_token_are_refused(tmp_path, user):
    # This app turns CSRF protection back on, the way it runs for real.
    app = create_app(
        {"TESTING": True, "DATABASE": str(tmp_path / "test.db"), "SECRET_KEY": "x"}
    )
    client = app.test_client()
    response = client.post("/login", data={"username": "skipper", "password": PASSWORD})
    assert response.status_code == 400


def test_passwords_are_never_stored_as_plain_text(user):
    assert PASSWORD not in user.password_hash
    assert user.check_password(PASSWORD)
    assert not user.check_password("wrong")


def test_logged_out_visitors_cannot_delete(client, make_entry):
    make_entry(title="Keep me")
    client.post("/entries/keep-me/delete")
    assert Entry.select().count() == 1
