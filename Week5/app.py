from flask import Flask, request, session
import mysql.connector
import requests
import os
import uuid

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

    <hr>

    <h2>Week 5 - Documentation</h2>

    <h3>1. Links</h3>
<ul>
    <li><a href="https://github.com/VV-OH/Linux-kurssi/tree/main/Week5">
        GitHub repo</a></li>
</ul>

<h3>Architecture</h3>
<p>
    Browser → Nginx → Flask (port 8002) →
    Ollama (port 11434) and MariaDB.
</p>
<p>
    Flask handles chat requests, Ollama generates responses
    using llama3.2:1b, and MariaDB stores conversation history.
</p>

<h3>CI/CD Pipeline</h3>
<ul>
    <li>Pull requests and pushes run linting and automated tests.</li>
    <li>Tests mock the database and Ollama.</li>
    <li>Successful pushes to main trigger automatic deployment.</li>
    <li>Deployment copies code, installs dependencies and
        updates configurations.</li>
    <li>Nginx configuration is tested before reloading.</li>
    <li>The health endpoint verifies deployment using the Git commit SHA.</li>
</ul>

<h3>Security</h3>
<p>
    The application runs under a dedicated non-login Linux user.
    MariaDB has a separate database and restricted application user.
    File ownership and permissions are configured to restrict access.
</p>
<p>
    Secrets are stored in a protected environment file on the server.
    GitHub Actions uses encrypted secrets and a separate SSH key.
    Ollama and Flask listen only on localhost.
</p>

<h3>Test Results</h3>
<ul>
    <li>Chat is publicly accessible and receives local model responses.</li>
    <li>Conversation history survives page reloads.</li>
    <li>New browser sessions start with an empty conversation.</li>
    <li>Flask and Ollama are not accessible directly from the internet.</li>
    <li>Two different commits were successfully deployed.</li>
    <li>Health endpoint returns the correct commit SHA.</li>
    <li>Failing tests prevent deployment.</li>
    <li>Services start automatically after reboot.</li>
    <li>Previous websites continue working.</li>
</ul>

<h3>Server Commands</h3>

<p><b>Systemd service user:</b></p>
<pre>
User=viikko5
Group=viikko5
</pre>

<p><b>Environment file permissions:</b></p>
<pre>
-rw-r----- 1 root viikko5 101 Nov 29 12:42 /etc/viikko5/viikko5.env
</pre>
<p>
    The environment file is owned by root and the viikko5
    group. Only root and members of the group can read it.
    Other users have no access.
</p>

<p><b>Application directory permissions:</b></p>
<pre>
drwxrwxr-x 5 viikko5 viikko5 4096 Nov 29 12:46
/home/ubuntu/Linux-kurssi/Week5
</pre>
<p>
    The application directory is owned by the viikko5
    service user and group.
</p>

<p><b>MariaDB privileges:</b></p>
<pre>
GRANT USAGE ON *.* TO 'viikko5user'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE
ON viikko5db.* TO 'viikko5user'@'localhost';
</pre>
<p>
    The database user viikko5user has access only to
    the viikko5db database and the permissions needed
    to manage chat messages.
</p>

<p><b>Network listening ports:</b></p>
<pre>
127.0.0.1:8002  Gunicorn (Week 5 application)
127.0.0.1:8000  Gunicorn (previous application)
127.0.0.1:3306  MariaDB
127.0.0.1:11434 Ollama
0.0.0.0:80      Nginx
[::]:80         Nginx
0.0.0.0:22      SSH
[::]:22         SSH
</pre>

<p>
    The Week 5 application, Ollama and MariaDB listen
    only on localhost. They are not directly exposed
    to the internet. Nginx handles public HTTP traffic
    and forwards requests to the application.
</p>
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
