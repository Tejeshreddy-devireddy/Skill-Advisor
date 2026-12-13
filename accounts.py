"""SQLite-backed accounts and session handling for the browser pages."""

from __future__ import annotations

import re
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import Flask, abort, current_app, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


_ACCOUNT_PAGES = {"index", "signup", "login", "logout", "dashboard", "workspace"}
_EMAIL = re.compile(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+")
_UNKNOWN_PASSWORD_HASH = generate_password_hash(secrets.token_urlsafe(32))


def _db() -> sqlite3.Connection:
    if "accounts_db" not in g:
        path = Path(current_app.config["ACCOUNTS_DATABASE"])
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        connection = sqlite3.connect(path)
        connection.row_factory = sqlite3.Row
        g.accounts_db = connection
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
            """
        )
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
    submitted = request.form.get("csrf_token", "")
    return bool(expected and secrets.compare_digest(expected.encode(), submitted.encode()))


def _load_user() -> None:
    g.user = None
    if request.endpoint not in _ACCOUNT_PAGES:
        return
    user_id = session.get("user_id")
    if user_id is not None:
        g.user = _db().execute(
            "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if g.user is None:
            session.clear()


def account_required(view):
    @wraps(view)
    def protected_view(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return protected_view


def _start_session(user_id: int):
    session.clear()
    session["user_id"] = user_id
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

    if mode == "signup":
        if not 1 <= len(name) <= 80:
            return form_error("Enter a name between 1 and 80 characters.")
        if len(email) > 254 or not _EMAIL.fullmatch(email):
            return form_error("Enter a valid email address.")
        if not 8 <= len(password) <= 128:
            return form_error("Use a password between 8 and 128 characters.")

        connection = _db()
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)
                ON CONFLICT(email) DO NOTHING
                """,
                (name, email, generate_password_hash(password)),
            )
        if cursor.rowcount == 0:
            return form_error("An account already uses that email. Sign in to continue.", 409)
        return _start_session(cursor.lastrowid)

    if len(email) <= 254 and 1 <= len(password) <= 128:
        user = _db().execute(
            "SELECT id, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()
        password_hash = user["password_hash"] if user else _UNKNOWN_PASSWORD_HASH
        if check_password_hash(password_hash, password) and user is not None:
            return _start_session(user["id"])
    return form_error("The email or password is incorrect.", 401)


def init_accounts(app: Flask) -> None:
    app.config.setdefault("ACCOUNTS_DATABASE", Path(app.instance_path) / "accounts.sqlite3")
    app.teardown_appcontext(_close_db)
    app.before_request(_load_user)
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
        session.clear()
        return redirect(url_for("index"))

    @app.after_request
    def prevent_account_page_caching(response):
        if request.endpoint in _ACCOUNT_PAGES:
            response.cache_control.no_store = True
        return response
