# Keep a Learning Journal on Your Own Mac

A user guide for the Learning Journal · Michael Dinsmore · December 2026

I learn something new almost every day, and for years most of it slipped away by the next week. So I built a journal for it. The first version came together in 2020, and in 2026 I rebuilt it into something I actually use: a private place to write down what I learned, how long I spent on it, and where I found it.

This guide walks you through it from scratch. You don't need to know how to code. If you can copy and paste, you can do this.

**How long it takes:** about 15 minutes.

**What you'll get:** your own learning journal, running in your web browser and saved on your own Mac. You can tag your entries, search them, watch your learning streak grow, and download everything as a backup whenever you like.

This guide is written for Macs. The journal also works on Windows and Linux, but the steps and commands here are the Mac ones.

## Before you start

| You'll need | Why it matters |
|---|---|
| A Mac | Every step and command here is written for macOS. |
| Python 3.11 or newer | Python is the language the journal is written in. Step 1 shows you how to get it. |
| A web browser | The journal opens in Safari, Chrome, or any browser you like. |
| Internet, but only for setup | You need it to download Python, the project, and its tools. After that, everything runs offline. |

## A few words you'll see

You don't need to memorize these. Just come back here if a word trips you up.

| Word | What it means |
|---|---|
| **Terminal** | An app on your Mac where you type commands instead of clicking. You'll find it in Applications, inside the Utilities folder. |
| **Command** | One line you type into Terminal. You run it by pressing Return. |
| **Virtual environment** | A private toolbox for one project, so its tools never mix with anything else on your Mac. |
| **Flask** | The free tool that turns the journal into pages in your web browser. |
| **Markdown** | A simple way to add formatting by typing, like `**bold**` for **bold**. |
| **Tag** | A short label, like *python* or *cooking*, that groups related entries together. |

## Step 1: Install Python

1. Go to **python.org/downloads**.
2. Click the button to download the latest version for macOS.
3. Open the downloaded file and follow the installer.
4. Open **Terminal**. The quickest way is to press Command + Space, type *Terminal*, and press Return.
5. Type `python3 --version` and press Return.

> You're done when Terminal answers with Python 3.11 or newer, like Python 3.14.6.

## Step 2: Download the project

1. Go to **github.com/michaeldinsmore92/flask-learning-journal**.
2. Click the green **Code** button, then click **Download ZIP**.
3. Open your **Downloads** folder in Finder. If the ZIP file is still zipped, double-click it.

> You're done when you have a folder called **flask-learning-journal-main**.

## Step 3: Point Terminal at the project

Terminal needs to know which folder you're working in.

1. In Terminal, type `cd` and a space. Don't press Return yet.
2. Drag the **flask-learning-journal-main** folder from Finder into the Terminal window. Its location appears after `cd`.
3. Press Return.
4. Type `ls` and press Return.

> You're done when the list includes **journal**, **README.md**, and **requirements.txt**.

## Step 4: Make a virtual environment

This gives the journal its own toolbox, so it can't bump into anything else on your Mac.

1. Type `python3 -m venv .venv` and press Return. It takes a few seconds and prints nothing. That's normal.
2. Type `source .venv/bin/activate` and press Return.

> You're done when **(.venv)** appears at the start of the line in Terminal.

## Step 5: Install the tools the journal uses

1. Type `python3 -m pip install -r requirements.txt` and press Return.
2. Give it a minute to finish.

> You're done when you see a line that starts with "Successfully installed." If a note about a newer version of pip shows up after it, you can ignore it.

## Step 6: Create your account

Anyone who opens the journal can read it, but only you can write in it. This step makes the account you'll log in with.

1. Type `flask --app journal create-user` and press Return.
2. When it says **Pick a username**, type a name and press Return.
3. When it says **Pick a password**, type a password of at least 8 characters and press Return. Nothing shows up while you type. That's Terminal keeping your password private, not a problem.
4. When it says **Repeat for confirmation**, type the same password again and press Return.

> You're done when Terminal says **Done. Log in as** and your username.

## Step 7: Start the journal

1. Optional: if you'd like to see the journal with a few entries already in it, type `flask --app journal seed` and press Return. It adds six sample entries that you can edit or delete later.
2. Type `flask --app journal run --port 8000` and press Return.
3. Open your web browser and go to **http://127.0.0.1:8000**.

Keep this Terminal window open while you use the journal. Closing it turns the journal off. When you're finished for the day, click the Terminal window and press Control + C.

> You're done when you see the **Learning Journal** page in your browser.

## Step 8: Write your first entry

1. Click **Log in** at the top right, and log in with the username and password from Step 6.
2. Click **New entry**.
3. Fill in the boxes. The table below explains each one.
4. Click **Save entry**.

| Box | What to put in it |
|---|---|
| **Title** | A short name for what you learned, like *How SQL joins work*. |
| **Date** | The day you learned it. It starts on today. |
| **Minutes spent** | A whole number, like 45. For an hour and a half, type 90. |
| **What I learned** | A few sentences in your own words. Markdown works here. |
| **Resources to remember** | Optional. Links, books, or videos. Paste a web address and it becomes a link. |
| **Tags** | Optional. A few labels separated by commas, like *python, flask*. |

If something's missing, the journal lists what to fix at the top of the page and next to each box. Fix those, and click **Save entry** again.

Here's the Markdown you'll probably use most:

| Type this | To get this |
|---|---|
| `**important**` | **important** |
| `*a little emphasis*` | *a little emphasis* |
| `- one thing` on its own line | A bulleted list |
| `1. first step` on its own line | A numbered list |
| `` `print("hi")` `` | A bit of code, in a code font |

> You're done when your entry shows up with a "Saved" message above it.

## Step 9: Find things again

The journal gives you three ways back to an entry:

- **Search:** type a word into the search box on the home page and click **Search**.
- **Tags:** click any tag to see every entry with that tag.
- **The progress panel:** on the home page, it shows how many entries you've written, your total time spent learning, and your current streak (how many days in a row you've written an entry).

> You're done when you've found your first entry by clicking one of its tags.

## Step 10: Back up your journal

Your entries are saved on your Mac automatically, every time you click save. A backup is a copy you keep somewhere else, just in case.

1. While you're logged in, click **Export** at the top of the page.
2. Your browser downloads one file with every entry in it, named with today's date.
3. Keep that file somewhere safe, like an external drive or a cloud folder.

The file is plain Markdown, so you can open it in any text editor, even without the journal.

Your journal itself lives in the **instance** folder inside the project. Never share the **secret_key** file in there, and if you move to a new Mac, copy the whole project folder.

> You're done when the **learning-journal** file is in your Downloads folder.

## Coming back tomorrow

You only set things up once. To open your journal again on another day:

1. Open Terminal and point it at the project folder, the same way as in Step 3.
2. Type `source .venv/bin/activate` and press Return.
3. Type `flask --app journal run --port 8000` and press Return.
4. Go to **http://127.0.0.1:8000**.

## If something goes wrong

| What you see | What's probably happening | What to try |
|---|---|---|
| command not found: python3 | Python isn't installed yet | Go back to Step 1. After installing, close Terminal and open it again. |
| command not found: flask | The virtual environment isn't switched on | Type `source .venv/bin/activate` and press Return, then try again. |
| No such file or directory | Terminal isn't in the project folder | Go back to Step 3. |
| Address already in use | Something else is using port 8000 | Use `--port 8001` instead, and go to http://127.0.0.1:8001. |
| The page won't load | The journal isn't running | Check that the Terminal window from Step 7 is still open. If not, follow "Coming back tomorrow." |
| That username and password don't match | A typo, Caps Lock, or a forgotten password | Try again. Forgot it? In Terminal, type `flask --app journal change-password` and follow the prompts. |

Thanks for reading. Now go learn something, and write it down!

---

© 2026 Michael Dinsmore. Built with Flask and Peewee.
