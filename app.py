from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

DB_NAME = "todos.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            isComplete INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/", methods=["GET"])
def home():
    return {
        "service": "todo servisi",
        "version": "1.0"
    }

# GET /todos -> tüm todolar
@app.route("/todos", methods=["GET"])
def get_todos():
    conn = get_db()
    todos = conn.execute("SELECT * FROM todos").fetchall()
    conn.close()

    result = []
    for t in todos:
        result.append({
            "id": t["id"],
            "task": t["task"],
            "isComplete": bool(t["isComplete"])
        })
    return jsonify(result)

# GET /todos/<id>
@app.route("/todos/<int:todo_id>", methods=["GET"])
def get_todo(todo_id):
    conn = get_db()
    todo = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    conn.close()

    if not todo:
        return jsonify({"error": "Todo not found"}), 404

    return jsonify({
        "id": todo["id"],
        "task": todo["task"],
        "isComplete": bool(todo["isComplete"])
    })

# POST /todos
@app.route("/todos", methods=["POST"])
def create_todo():
    data = request.json
    task = data.get("task")
    is_complete = data.get("isComplete", False)

    if not task:
        return jsonify({"error": "task is required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (task, isComplete) VALUES (?, ?)",
        (task, int(is_complete))
    )
    conn.commit()
    todo_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": todo_id,
        "task": task,
        "isComplete": is_complete
    }), 201

# PUT /todos/<id>
@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    data = request.json
    task = data.get("task")
    is_complete = data.get("isComplete")

    conn = get_db()
    cursor = conn.cursor()

    existing = cursor.execute(
        "SELECT * FROM todos WHERE id = ?", (todo_id,)
    ).fetchone()

    if not existing:
        conn.close()
        return jsonify({"error": "Todo not found"}), 404

    cursor.execute(
        """
        UPDATE todos
        SET task = ?, isComplete = ?
        WHERE id = ?
        """,
        (
            task if task is not None else existing["task"],
            int(is_complete) if is_complete is not None else existing["isComplete"],
            todo_id
        )
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Todo updated"})

# DELETE /todos/<id>
@app.route("/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Todo deleted"})

if __name__ == "__main__":
    app.run(debug=True)