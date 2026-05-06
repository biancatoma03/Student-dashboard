from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date

app = Flask(__name__)


def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT,
            deadline TEXT,
            priority TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db_connection()

    tasks_count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    pending_tasks = conn.execute("SELECT COUNT(*) FROM tasks WHERE status = 'Pending'").fetchone()[0]
    exams_count = conn.execute("SELECT COUNT(*) FROM exams").fetchone()[0]

    upcoming_exams = conn.execute("""
        SELECT * FROM exams
        WHERE exam_date >= ?
        ORDER BY exam_date ASC
        LIMIT 3
    """, (date.today().isoformat(),)).fetchall()

    conn.close()

    return render_template(
        "index.html",
        tasks_count=tasks_count,
        pending_tasks=pending_tasks,
        exams_count=exams_count,
        upcoming_exams=upcoming_exams
    )


@app.route("/tasks")
def tasks():
    conn = get_db_connection()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY deadline ASC").fetchall()
    conn.close()
    return render_template("tasks.html", tasks=tasks)


@app.route("/add-task", methods=["POST"])
def add_task():
    title = request.form["title"]
    subject = request.form["subject"]
    deadline = request.form["deadline"]
    priority = request.form["priority"]

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO tasks (title, subject, deadline, priority)
        VALUES (?, ?, ?, ?)
    """, (title, subject, deadline, priority))
    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/complete-task/<int:task_id>")
def complete_task(task_id):
    conn = get_db_connection()
    conn.execute("UPDATE tasks SET status = 'Done' WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/exams")
def exams():
    conn = get_db_connection()
    exams = conn.execute("SELECT * FROM exams ORDER BY exam_date ASC").fetchall()
    conn.close()
    return render_template("exams.html", exams=exams)


@app.route("/add-exam", methods=["POST"])
def add_exam():
    subject = request.form["subject"]
    exam_date = request.form["exam_date"]
    notes = request.form["notes"]

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO exams (subject, exam_date, notes)
        VALUES (?, ?, ?)
    """, (subject, exam_date, notes))
    conn.commit()
    conn.close()

    return redirect("/exams")


@app.route("/pomodoro")
def pomodoro():
    return render_template("pomodoro.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)