"""SQLite and PostgreSQL accounts and session handling for the browser pages."""

from __future__ import annotations

import hashlib
import time
import json
import re
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import Flask, abort, current_app, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


_ACCOUNT_PAGES = {"index", "signup", "login", "logout", "dashboard", "workspace"}
_EMAIL = re.compile(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+")
_UNKNOWN_PASSWORD_HASH = generate_password_hash(secrets.token_urlsafe(32))


class Postgres:
    """Use the same parameterized account queries with a hosted PostgreSQL database."""
    def __init__(self, url):
        import psycopg2
        from psycopg2.extras import DictCursor
        self.connection = psycopg2.connect(url, sslmode="require", connect_timeout=10,
                                           cursor_factory=DictCursor)
        self.connection.autocommit = True

    def execute(self, sql, args=()):
        cursor = self.connection.cursor()
        cursor.execute(sql.replace("?", "%s"), args)
        return cursor

    def __enter__(self):
        self.connection.__enter__()
        return self

    def __exit__(self, *exc):
        return self.connection.__exit__(*exc)

    def close(self):
        self.connection.close()


def _db():
    if "accounts_db" not in g:
        url = current_app.config.get("DATABASE_URL")
        if url:
            connection = Postgres(url)
        else:
            path = Path(current_app.config["ACCOUNTS_DATABASE"])
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            connection = sqlite3.connect(path)
            connection.execute("PRAGMA foreign_keys = ON")
            connection.row_factory = sqlite3.Row
        g.accounts_db = connection
        identity = "SERIAL" if url else "INTEGER"
        connection.execute(
            f"""
            CREATE TABLE IF NOT EXISTS users (
                id {identity} PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
            """
        )
        connection.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                section TEXT NOT NULL,
                payload TEXT NOT NULL,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY(user_id, section)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                digest TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                expires INTEGER NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS auth_attempts (
                client TEXT NOT NULL, created INTEGER NOT NULL
            )
        """)
    return g.accounts_db


def _close_db(_error: BaseException | None) -> None:
    connection = g.pop("accounts_db", None)
    if connection is not None:
        connection.close()


def _csrf_token() -> str:
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def _valid_csrf() -> bool:
    expected = session.get("csrf_token")
    submitted = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
    return bool(expected and secrets.compare_digest(expected.encode(), submitted.encode()))


def _digest():
    return hashlib.sha256(session["sid"].encode()).hexdigest()


def _load_user() -> None:
    g.user = None
    if not session.get("sid"):
        if "user_id" in session:
            session.clear()
        return
    db = _db()
    now = int(time.time())
    g.user = db.execute("""
        SELECT u.id, u.name, u.email FROM users u JOIN sessions s ON s.user_id=u.id
        WHERE s.digest=? AND s.expires>?
    """, (_digest(), now)).fetchone()
    if g.user is None:
        session.clear()
        return
    with db:
        db.execute("UPDATE sessions SET expires=? WHERE digest=?", (now + 1800, _digest()))


def account_required(view):
    @wraps(view)
    def protected_view(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return protected_view


def _start_session(user_id: int):
    session.clear()
    session["sid"] = secrets.token_urlsafe(32)
    now = int(time.time())
    db = _db()
    with db:
        db.execute("DELETE FROM sessions WHERE expires<=?", (now,))
        db.execute("INSERT INTO sessions VALUES (?, ?, ?)", (_digest(), user_id, now + 1800))
    return redirect(url_for("dashboard"))


def _auth_form(mode: str):
    if g.user is not None:
        return redirect(url_for("dashboard"))
    if request.method == "GET":
        return render_template("auth.html", mode=mode, error=None, name="", email="")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().casefold()
    password = request.form.get("password", "")

    def form_error(message: str, status: int = 400):
        return render_template("auth.html", mode=mode, error=message, name=name, email=email), status

    if not _valid_csrf():
        return form_error("The form expired. Please try again.")

    if mode == "login":
        db = _db()
        client = request.remote_addr or "local"
        now = int(time.time())
        with db:
            db.execute("DELETE FROM auth_attempts WHERE created<=?", (now - 300,))
            if db.execute("SELECT COUNT(*) FROM auth_attempts WHERE client=?", (client,)).fetchone()[0] >= 10:
                return form_error("Too many attempts. Try again in five minutes.", 429)
            db.execute("INSERT INTO auth_attempts VALUES (?,?)", (client, now))

    if mode == "signup":
        if not 1 <= len(name) <= 80:
            return form_error("Enter a name between 1 and 80 characters.")
        if len(email) > 254 or not _EMAIL.fullmatch(email):
            return form_error("Enter a valid email address.")
        if not 8 <= len(password) <= 128 or not password.strip():
            return form_error("Use a password between 8 and 128 characters.")

        connection = _db()
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)
                ON CONFLICT(email) DO NOTHING RETURNING id
                """,
                (name, email, generate_password_hash(password)),
            )
            inserted = cursor.fetchone()
        if inserted is None:
            return form_error("An account already uses that email. Sign in to continue.", 409)
        return _start_session(inserted["id"])

    if len(email) <= 254 and 1 <= len(password) <= 128:
        user = _db().execute(
            "SELECT id, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()
        password_hash = user["password_hash"] if user else _UNKNOWN_PASSWORD_HASH
        if check_password_hash(password_hash, password) and user is not None:
            with db:
                db.execute("DELETE FROM auth_attempts WHERE client=?", (client,))
            return _start_session(user["id"])
    return form_error("The email or password is incorrect.", 401)


def saved_progress():
    rows = _db().execute("SELECT section, payload FROM progress WHERE user_id = ?", (g.user["id"],))
    return {row["section"]: json.loads(row["payload"]) for row in rows}


def save_progress(section, value):
    """Only server-generated results or validated personal progress reach storage."""
    db = _db()
    with db:
        user_id = g.user["id"]
        if section == "last-analysis":
            previous = saved_progress().get(section, {})
            if any(previous.get(k) != value.get(k) for k in ("role", "language", "missing_core")):
                db.execute("DELETE FROM progress WHERE user_id=? AND section='roadmap'", (user_id,))
        db.execute("""
            INSERT INTO progress(user_id, section, payload) VALUES (?, ?, ?)
            ON CONFLICT(user_id, section) DO UPDATE SET
                payload=excluded.payload, updated_at=CURRENT_TIMESTAMP
        """, (user_id, section, json.dumps(value, ensure_ascii=False, allow_nan=False)))


def _valid_progress(key, value):
    if key == "goal":
        return type(value) in (int, float) and 0.5 <= value <= 12 and (value * 2) % 1 == 0
    if key == "quiz":
        return (isinstance(value, dict) and set(value) == {"score", "total"}
                and all(type(n) is int for n in value.values())
                and 0 <= value["score"] <= value["total"] <= 30 and value["total"] > 0)
    if key == "tracker":
        return isinstance(value, list) and len(value) <= 500 and all(
            isinstance(t, dict) and set(t) == {"id", "text", "done"}
            and type(t["id"]) in (int, float) and 0 < t["id"] < 2**53
            and isinstance(t["done"], bool) and isinstance(t["text"], str)
            and 0 < len(t["text"].strip()) <= 1000 for t in value
        )
    return False


def init_accounts(app: Flask) -> None:
    app.config.setdefault("ACCOUNTS_DATABASE", Path(app.instance_path) / "accounts.sqlite3")
    app.teardown_appcontext(_close_db)
    @app.before_request
    def load_session():
        api = request.path.startswith("/api/")
        if not api and request.endpoint not in _ACCOUNT_PAGES:
            g.user = None
            return
        _load_user()
        if api:
            if g.user is None:
                return jsonify(error="Please sign in to continue."), 401
            if request.method not in {"GET", "HEAD", "OPTIONS"} and not _valid_csrf():
                return jsonify(error="Session changed. Reload the workspace."), 403

    @app.post("/api/progress")
    def update_progress():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not _valid_progress(data.get("key"), data.get("value")):
            return jsonify(error="Invalid progress data."), 400
        save_progress(data["key"], data["value"])
        return "", 204


    app.add_template_global(_csrf_token, "csrf_token")

    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        return _auth_form("signup")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        return _auth_form("login")

    @app.post("/logout")
    @account_required
    def logout():
        if not _valid_csrf():
            abort(400)
        db = _db()
        with db:
            db.execute("DELETE FROM sessions WHERE digest=?", (_digest(),))
        session.clear()
        return redirect(url_for("index"))

    @app.after_request
    def prevent_account_page_caching(response):
        if request.endpoint in _ACCOUNT_PAGES:
            response.cache_control.no_store = True
        return response
