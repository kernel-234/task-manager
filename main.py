from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import sqlite3
import os

app = Flask(__name__)
CORS(app)

DB_NAME = "taskmanager.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT DEFAULT 'Not Completed',
            created_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ========== Simple Admin Login ==========
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        return jsonify({"message": "Login successful", "token": "admin-token"})
    return jsonify({"detail": "Invalid username or password"}), 401

@app.route("/tasks", methods=["GET"])
def get_tasks():
    conn = get_db()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    conn.close()
    result = []
    for t in tasks:
        result.append({
            "id": t["id"],
            "title": t["title"],
            "status": t["status"],
            "created_at": t["created_at"]
        })
    return jsonify(result)

@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    title = data.get("title")
    if not title:
        return jsonify({"detail": "Title is required"}), 400

    created_at = datetime.utcnow().isoformat()
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO tasks (title, status, created_at) VALUES (?, ?, ?)",
        (title, "Not Completed", created_at)
    )
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": task_id,
        "title": title,
        "status": "Not Completed",
        "created_at": created_at
    })

@app.route("/tasks/<int:task_id>/status", methods=["PUT"])
def update_status(task_id):
    data = request.get_json()
    status = data.get("status")

    if status not in ["Completed", "Not Completed"]:
        return jsonify({"detail": "Invalid status"}), 400

    conn = get_db()
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        conn.close()
        return jsonify({"detail": "Task not found"}), 404

    conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
    conn.commit()
    conn.close()

    return jsonify({
        "id": task_id,
        "title": task["title"],
        "status": status,
        "created_at": task["created_at"]
    })

@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db()
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        conn.close()
        return jsonify({"detail": "Task not found"}), 404

    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Task deleted successfully"})

@app.route("/")
def root():
    return jsonify({"message": "Task Manager API is running"})

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8000)
