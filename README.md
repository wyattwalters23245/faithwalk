# FaithWalk

FaithWalk is a small web app for daily scripture and journaling. It shows a new Bible verse and short devotional each day, and gives you a place to write down your prayers and reflections and look back on them later.

I built it for my database course (CS 348) at Purdue.

![FaithWalk dashboard with the verse of the day](screenshots/dashboard.png)

## What it does

- Shows a verse and devotional that change every day
- Lets you write, edit, and delete journal entries
- Lets you reflect on the day's verse, and keeps that verse attached to the entry
- Filters past entries by date and category, with a count for each category
- Marks the days you wrote on a calendar

![History page with filters, category totals, and calendar](screenshots/history.png)

## Built with

Python, Flask, PostgreSQL, and plain HTML, CSS, and JavaScript.

## Run it yourself

You'll need [Python](https://www.python.org/downloads/) 3.10 or newer and [PostgreSQL](https://www.postgresql.org/download/). When you install PostgreSQL, keep the default port (5432) and remember the password you pick for the `postgres` user.

**1. Get the code**

```
git clone https://github.com/wyattwalters23245/faithwalk.git
cd faithwalk
```

No Git? Click the green **Code** button at the top of this page, choose **Download ZIP**, unzip it, and open a terminal in that folder.

**2. Set up the database**

Open pgAdmin, which comes with the PostgreSQL installer on Windows and Mac.

1. Create a new database named `faithwalk`.
2. Right-click it and open the Query Tool.
3. Open `schema.sql` from this folder and run it.

That creates the tables and adds the verses and categories. If you'd rather use the command line:

```
createdb -U postgres faithwalk
psql -U postgres -d faithwalk -f schema.sql
```

**3. Install the Python packages and start the app**

Swap in your own PostgreSQL password.

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:FAITHWALK_DB_PASSWORD = "your-password"
.\.venv\Scripts\python.exe app.py
```

Mac or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export FAITHWALK_DB_PASSWORD="your-password"
.venv/bin/python app.py
```

Then go to http://127.0.0.1:5000. You'll need to set the password again each time you open a new terminal.

## How the database works

There are four tables: `categories`, `bible_verses`, `journal_entries`, and `journal_edit_history`.

- **SQL injection:** anything a user types is passed to PostgreSQL as a query parameter, never pasted into the SQL itself.
- **Transactions:** editing an entry also records the edit in the history table. Both happen in one transaction, so if one fails, neither is saved.
- **Indexes:** journal entries are indexed by date, and by category and date together, since those are the filters on the history page.

## Tests

```
python -m unittest test_reflections
```

Use the Python inside `.venv` for this. The tests don't need a database. `verify_frontend.py` checks the pages against your real database and undoes its changes when it's done.

## Good to know

- There are no user accounts, so run it on your own computer and don't put it on the open internet as is.
- The verses come from a mix of Bible translations, and a few are paraphrased.
- `migrate.py` was for upgrading an older version of my database. You can ignore it if you're starting fresh.
