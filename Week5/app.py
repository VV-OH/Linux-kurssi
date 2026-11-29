from flask import Flask, request, session
import mysql.connector
import requests
import os
import uuid
import sys

print("DB_USER =", os.getenv("DB_USER"), flush=True)

app = Flask(__name__)
app.secret_key = "change_this_later"


def get_db():

    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


@app.route("/", methods=["GET", "POST"])
def home():

    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())

    session_id = session["session_id"]

    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        prompt = request.form["message"]

        cursor.execute(
            "INSERT INTO messages "
            "(session_id, role, message) "
            "VALUES (%s, %s, %s)",
            (session_id, "user", prompt)
        )
        conn.commit()

        r = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "llama3.2:1b",
                "prompt": prompt,
                "stream": False
            }
        )

        response_text = r.json()["response"]

        cursor.execute(
            "INSERT INTO messages "
            "(session_id, role, message) "
            "VALUES (%s, %s, %s)",
            (session_id, "assistant", response_text)
        )
        conn.commit()

    cursor.execute(
        "SELECT role, message FROM messages WHERE session_id=%s ORDER BY id",
        (session_id,)
    )

    history = cursor.fetchall()

    chat_html = ""

    for role, message in history:
        chat_html += f"<p><b>{role}:</b> {message}</p>"

    conn.close()

    return f"""
    <h1>Week 5 Chat</h1>

    <form method="post">
        <input name="message" required>
        <button type="submit">Send</button>
    </form>

    <hr>

    {chat_html}
    """


@app.route("/health")
def health():

    try:
        with open("version.txt", "r") as file:
            commit = file.read().strip()
    except FileNotFoundError:
        commit = "unknown"

    return {
        "commit": commit
    }


if __name__ == "__main__":
    app.run()
