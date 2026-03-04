from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tickets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        issue_type TEXT,
        description TEXT,
        priority TEXT,
        status TEXT DEFAULT 'Open',
        resolution TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():

    name = request.form["name"]
    issue_type = request.form["issue_type"]
    description = request.form["description"]
    priority = request.form["priority"]

    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO tickets (name, issue_type, description, priority)
    VALUES (?, ?, ?, ?)
    """,(name,issue_type,description,priority))

    conn.commit()
    conn.close()

    return redirect("/tickets")


@app.route("/tickets")
def tickets():

    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tickets")
    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status='Open'")
    open_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status='Resolved'")
    resolved_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status='In Progress'")
    progress_count = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "tickets.html",
        tickets=data,
        open_count=open_count,
        resolved_count=resolved_count,
        progress_count=progress_count
    )


@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    status = request.form["status"]
    resolution = request.form["resolution"]

    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE tickets
    SET status=?, resolution=?
    WHERE id=?
    """,(status,resolution,id))

    conn.commit()
    conn.close()

    return redirect("/tickets")


if __name__ == "__main__":
    app.run(debug=True)