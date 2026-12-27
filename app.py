from flask import Flask, render_template, request, redirect, url_for, abort
from datetime import date, datetime
from zoneinfo import ZoneInfo
import psycopg
from psycopg.rows import dict_row
import os

app = Flask(__name__)

APP_TIMEZONE = ZoneInfo('America/Indiana/Indianapolis')
ROTATION_ANCHOR = date(2026, 10, 20)


def application_date():
    return datetime.now(APP_TIMEZONE).date()


@app.context_processor
def date_context():
    return {'application_today': application_date()}


def daily_verse(cursor, selected_date=None):
    cursor.execute('''SELECT verse_id, reference, verse_text, devotional
                      FROM bible_verses ORDER BY rotation_order NULLS LAST, verse_id''')
    verses = cursor.fetchall()
    if not verses:
        return None
    return verses[((selected_date or application_date()) - ROTATION_ANCHOR).days % len(verses)]


# Connect to PostgreSQL
def get_db_connection():
    return psycopg.connect(
        host="localhost",
        dbname="faithwalk",
        user="postgres",
        password=os.environ["FAITHWALK_DB_PASSWORD"],
        port=5432,
        row_factory=dict_row
    )


# Home page: Display the daily Bible verse
@app.route("/")
def home():
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            verse = daily_verse(cursor)

    return render_template("index.html", verse=verse)


# Journal page: Display entries and categories
@app.route("/journal")
def journal():
    reflection_verse = None
    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            if request.args.get('verse_id'):
                cursor.execute('SELECT verse_id, reference, verse_text FROM bible_verses WHERE verse_id = %s',
                               (request.args.get('verse_id', type=int),))
                reflection_verse = cursor.fetchone()
                if reflection_verse is None:
                    abort(404)

            # Retrieve categories for the dropdown
            cursor.execute("""
                SELECT category_id, category_name
                FROM categories
                ORDER BY category_name
            """)
            categories = cursor.fetchall()

            # Retrieve saved journal entries
            cursor.execute("""
                SELECT
                    j.entry_id,
                    j.title,
                    j.content,
                    j.created_at,
                    c.category_name, v.reference, v.verse_text
                FROM journal_entries j
                LEFT JOIN categories c
                    ON j.category_id = c.category_id
                LEFT JOIN bible_verses v ON j.verse_id = v.verse_id
                ORDER BY j.created_at DESC, j.entry_id DESC
            """)
            entries = cursor.fetchall()

    return render_template(
        "journal.html",
        categories=categories,
        entries=entries,
        reflection_verse=reflection_verse
    )


# Add a new journal entry
@app.route("/journal/add", methods=["POST"])
def add_journal():
    title = request.form["title"]
    content = request.form["content"]
    category_id = request.form["category_id"]
    verse_id = request.form.get('verse_id', type=int)

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            if verse_id is not None:
                cursor.execute('SELECT reference FROM bible_verses WHERE verse_id = %s', (verse_id,))
                verse = cursor.fetchone()
                if verse is None:
                    abort(400)
                title = 'Reflection on ' + verse['reference']
            cursor.execute("""
                INSERT INTO journal_entries
                    (title, content, category_id, verse_id)
                VALUES (%s, %s, %s, %s)
            """, (title, content, category_id, verse_id))

    return redirect(url_for("journal"))


# Delete a journal entry
@app.route("/journal/delete/<int:entry_id>", methods=["POST"])
def delete_journal(entry_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                DELETE FROM journal_entries
                WHERE entry_id = %s
            """, (entry_id,))

    return redirect(url_for("journal"))


# Display the edit journal page
@app.route("/journal/edit/<int:entry_id>")
def edit_journal(entry_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT j.*, v.reference, v.verse_text
                FROM journal_entries j
                LEFT JOIN bible_verses v ON j.verse_id = v.verse_id
                WHERE j.entry_id = %s
            """, (entry_id,))
            entry = cursor.fetchone()

            cursor.execute("""
                SELECT category_id, category_name
                FROM categories
                ORDER BY category_name
            """)
            categories = cursor.fetchall()

    if entry is None:
        return "Journal entry not found", 404

    return render_template(
        "edit_journal.html",
        entry=entry,
        categories=categories
    )


# Update an existing journal entry
@app.route("/journal/update/<int:entry_id>", methods=["POST"])
def update_journal(entry_id):
    title = request.form["title"]
    content = request.form["content"]
    category_id = request.form["category_id"]

    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                UPDATE journal_entries
                SET title = %s,
                    content = %s,
                    category_id = %s
                WHERE entry_id = %s
            """, (title, content, category_id, entry_id))

            if cursor.rowcount == 0:
                return "Journal entry not found", 404

            cursor.execute("""
                INSERT INTO journal_edit_history (entry_id)
                VALUES (%s)
            """, (entry_id,))

    return redirect(url_for("journal"))

# Journal History and Reports
@app.route("/history")
def history():
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")
    category_id = request.args.get("category_id", "")

    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            # Retrieve categories dynamically
            cursor.execute("""
                SELECT category_id, category_name
                FROM categories
                ORDER BY category_name
            """)
            categories = cursor.fetchall()

            # Build the report query
            query = """
                SELECT
                    j.entry_id,
                    j.title,
                    j.content,
                    j.created_at,
                    c.category_name, v.reference, v.verse_text
                FROM journal_entries j
                LEFT JOIN categories c
                    ON j.category_id = c.category_id
                LEFT JOIN bible_verses v ON j.verse_id = v.verse_id
                WHERE 1=1
            """

            params = []

            if start_date:
                query += " AND j.created_at >= %s::date"
                params.append(start_date)

            if end_date:
                query += " AND j.created_at < (%s::date + INTERVAL '1 day')"
                params.append(end_date)

            if category_id:
                query += " AND j.category_id = %s"
                params.append(int(category_id))

            query += " ORDER BY j.created_at DESC, j.entry_id DESC"

            cursor.execute(query, params)
            entries = cursor.fetchall()

    # Calculate report statistics
    total_entries = len(entries)

    category_counts = {}
    for entry in entries:
        category = entry["category_name"] or "Uncategorized"
        category_counts[category] = category_counts.get(category, 0) + 1

    return render_template(
        "history.html",
        entries=entries,
        categories=categories,
        total_entries=total_entries,
        category_counts=category_counts,
        start_date=start_date,
        end_date=end_date,
        selected_category=category_id
    )

if __name__ == "__main__":
    app.run(debug=True)
