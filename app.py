
from flask import Flask, render_template, request, redirect, url_for, abort
import sqlite3
from pathlib import Path
from contextlib import closing

app = Flask(__name__)

DB_PATH = Path(__file__).resolve().parent / "clouddesk.db"


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'Open'
            )
        """)
        conn.commit()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/create-ticket", methods=["GET", "POST"])
def create_ticket():

    if request.method == "POST":

        employee_name = request.form["employee_name"]
        title = request.form["title"]
        category = request.form["category"]
        priority = request.form["priority"]
        description = request.form["description"]

        with closing(sqlite3.connect(DB_PATH)) as conn:
            conn.execute("""
                INSERT INTO tickets
                (employee_name, title, category, priority, description)
                VALUES (?, ?, ?, ?, ?)
            """, (employee_name, title, category, priority, description))

            conn.commit()

        return redirect(url_for("view_tickets"))

    return render_template("create_ticket.html")


@app.route("/view-tickets")
def view_tickets():

    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        tickets = conn.execute(
            "SELECT * FROM tickets ORDER BY id DESC"
        ).fetchall()

    return render_template("view_tickets.html", tickets=tickets)


@app.route("/update-ticket/<int:ticket_id>", methods=["POST"])
def update_ticket(ticket_id):

    status = request.form.get("status")

    if status not in ["Open", "In Progress", "Resolved"]:
        abort(400)

    with closing(sqlite3.connect(DB_PATH)) as conn:
        result = conn.execute(
            "UPDATE tickets SET status = ? WHERE id = ?",
            (status, ticket_id)
        )

        if result.rowcount == 0:
            abort(404)

        conn.commit()

    return redirect(url_for("view_tickets"))


if __name__ == "__main__":
    init_db()
    app.run()
