# Learning Journal

A small Flask app for writing down what you learn, one day at a time.

I first built this in November 2020. Six years later, I came back and rebuilt it from the ground up: new structure, real tags, search, a progress panel, logins, tests, and a lot of care for accessibility and security. It's still the same idea, just grown up.

![The Learning Journal home page, showing six entries, a progress panel, and tags](images/home.png)

**New to Python?** Start with the [user guide](docs/USER_GUIDE.md). It walks you through everything, from installing Python to writing your first entry, and nobody expects you to know how to code. There's a [PDF version](docs/Learning_Journal_User_Guide.pdf) too.

## What it does

- **Write entries** with a title, a date, how long you spent, what you learned, and resources to remember.
- **Format with Markdown:** bold, lists, links, code, and tables all work.
- **Tag your entries,** and every tag gets its own page.
- **Search** titles, notes, and resources.
- **Watch your progress:** a panel adds up your entries, your total time, and your current streak.
- **Export everything** to one Markdown file whenever you want a backup.
- **Log in to write.** Anyone can read; only you can add, edit, or delete.
- **Dark mode** that follows your computer's setting.

It runs on zero JavaScript and loads nothing from outside sites, so the whole journal lives on your own computer.

## Quick start (Mac)

You need Python 3.11 or newer. From the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
flask --app journal create-user
flask --app journal run --port 8000
```

Then open **http://127.0.0.1:8000** in your browser.

Want to see it with some entries already in it? Run `flask --app journal seed` before you start it. It adds six sample entries.

I use port 8000 because on many Macs, AirPlay Receiver is already sitting on port 5000, which is Flask's usual port.

## Then and now

| | 2020 (version 1) | 2026 (version 2) |
|---|---|---|
| Structure | Everything in one `app.py` | An app factory with two blueprints |
| Deleting | A plain link deleted right away | An "Are you sure?" page, then a protected form |
| Editing | Empty boxes; you retyped every field | Your entry, filled in and ready to change |
| Dates | Every entry got the date the app started | The date you pick, newest first |
| Time spent | Free text, like "1 Hour" | Minutes, added up in the progress panel |
| Tags | One line of text | Real tags, each with its own page |
| Accounts | None | Log in to write; passwords are hashed |
| Secret key | Written into the code | Made on first run and kept out of Git |
| Tests | None | 31 automated tests on Python 3.11 to 3.14 |
| Packages | 39 pinned, many never used | 6 |

The full list is in the [changelog](CHANGELOG.md).

## Accessibility

I built this to meet WCAG 2.2 at level AA, and I checked it as I went.

- Every text color passes the 4.5 to 1 contrast ratio, in light mode and in dark mode.
- Errors never rely on color alone. Each one gets a written message next to its field and a linked list at the top of the form.
- A "Skip to the main content" link comes first when you press Tab.
- Every field has a real label, and hints and errors are connected to their fields for screen readers.
- Buttons are at least 44 pixels tall, so they're easy to hit.

![The new entry form showing four errors, each with a written message and a red border](images/errors.png)

## Security

- **Passwords** are hashed, never stored as plain text.
- **Every form** carries a CSRF token, and deleting or logging out only happens through a form.
- **Logging in** shows the same message for a wrong username or a wrong password, so the page can't be used to guess names.
- **Redirects after login** only go to pages on this site.
- **Markdown** can't run code: HTML is shown as plain text, and `javascript:` links are refused.
- **Headers** block outside scripts and framing on every page.

## Running the tests

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest
```

GitHub runs the same tests on Python 3.11, 3.12, 3.13, and 3.14 every time I push a change.

## What's inside

| Path | What it holds |
|---|---|
| `journal/__init__.py` | Builds the app: settings, database, logins, security headers |
| `journal/models.py` | The database tables: users, entries, and tags |
| `journal/entries.py` | Every page for reading and writing entries |
| `journal/auth.py` | Logging in and out |
| `journal/cli.py` | The Terminal commands: `create-user`, `change-password`, `seed` |
| `journal/forms.py` | The forms and their error messages |
| `journal/text.py` | Markdown, web addresses, time spent, and streaks |
| `journal/templates/` | The HTML pages |
| `journal/static/` | The stylesheet and the icon |
| `tests/` | The automated tests |
| `docs/` | The user guide, in Markdown and PDF |

## Where your data lives

Your entries and your secret key live in a folder called `instance`, inside the project folder. Git ignores it on purpose, so your journal never ends up on GitHub by accident. To back up, use **Export** in the app, or copy the `instance` folder somewhere safe.

## Dark mode

![The Learning Journal home page in dark mode](images/home-dark.png)

---

© 2026 Michael Dinsmore. Built with [Flask](https://flask.palletsprojects.com/) and [Peewee](https://docs.peewee-orm.com/).
