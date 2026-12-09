# Changelog

Every change worth knowing about, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the version numbers follow [Semantic Versioning](https://semver.org/).

## 2.0.0 - 2026-12-08

The big rebuild. Version 2 starts with a fresh database, so entries from version 1 don't carry over.

### Added

- Logins. Anyone can read the journal, but only a logged-in user can add, edit, or delete.
- Terminal commands: `create-user`, `change-password`, and `seed` (six sample entries).
- Real tags. Each entry can have up to 10, and every tag has its own page.
- Search across titles, notes, and resources.
- A progress panel with your number of entries, total time spent, and current streak.
- Markdown in "What I learned" and "Resources to remember," with links made automatically.
- Export: download your whole journal as one Markdown file.
- An "Are you sure?" page before anything gets deleted.
- Pages of 10 entries, with links to newer and older entries.
- Dark mode that follows your computer's setting.
- Friendly error pages for "not found" and "something went wrong."
- 31 automated tests, and a GitHub workflow that runs them on Python 3.11, 3.12, 3.13, and 3.14.
- A user guide for beginners, in Markdown and PDF.

### Changed

- Split the single `app.py` into a package with an app factory and two blueprints.
- Time spent is now a number of minutes, so the app can add it up.
- Entry addresses use the title (`/entries/sql-joins`) instead of a number.
- Entries sort newest first by the date you chose.
- The secret key is made on first run and saved in the `instance` folder, outside of Git.
- The database file moved into the `instance` folder too.
- Resources and tags are now optional.
- Updated everything to current versions: Flask 3.1, Peewee 4.5, Flask-WTF 1.3, and WTForms 3.3.
- Restyled the whole app for WCAG 2.2 AA: stronger contrast, visible focus, a skip link, labeled errors, and bigger buttons.

### Fixed

- The date you entered was ignored when saving, and every entry got the date the app was started.
- The edit page showed empty boxes, so you had to retype every field to save a change.
- Deleting happened from a plain link, with no question and no protection.
- The app ran in debug mode, open to every computer on the network.

### Removed

- Most of `requirements.txt`. It listed 39 packages, many of them never used (like the Jupyter tools). Now it lists the 6 the app needs.
- Google Fonts and Material Icons. The app now loads nothing from outside sites.

## 1.0.0 - 2020-11-01

The first version. You could add, view, edit, and delete entries with a title, date, time spent, what you learned, resources, and tags.
