from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from werkzeug.security import check_password_hash

from app import create_app


class AccountsTest(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.database = Path(directory) / "accounts.sqlite3"
        self.app = create_app({
            "TESTING": True,
            "ACCOUNTS_DATABASE": self.database,
            "SECRET_KEY": "accounts-test-signing-key",
        })
        self.client = self.app.test_client()
        self.credentials = {
            "name": "Ravi Kumar",
            "email": " Ravi@Example.com ",
            "password": "a-long-test-password",
        }

    def csrf_token(self, path):
        self.assertEqual(self.client.get(path).status_code, 200)
        with self.client.session_transaction() as session:
            return session["csrf_token"]

    def signup(self):
        token = self.csrf_token("/signup")
        response = self.client.post("/signup", data={**self.credentials, "csrf_token": token})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/dashboard")

    def test_progress_validation_and_account_isolation(self):
        payload = {"key": "goal", "value": 3.5}
        def post(data, token=""):
            return self.client.post("/api/progress", json=data, headers={"X-CSRF-Token": token})

        self.assertEqual(post(payload).status_code, 401)
        self.signup()
        token = self.csrf_token("/workspace")
        self.assertEqual(post(payload, "invalid").status_code, 403)
        for key, value in (("goal", True), ("goal", 1.1), ("tracker", [{}]),
                           ("quiz", {"score": 3, "total": 2}), ("last-analysis", {})):
            self.assertEqual(post({"key": key, "value": value}, token).status_code, 400)
        self.assertEqual(post(payload, token).status_code, 204)
        self.assertIn(b'"goal": 3.5', self.client.get("/dashboard").data)
        self.client = self.app.test_client()
        self.credentials["email"] = "second@example.com"
        self.signup()
        self.assertNotIn(b'"goal": 3.5', self.client.get("/workspace").data)

    def test_every_api_requires_sign_in_and_csrf(self):
        routes = [rule for rule in self.app.url_map.iter_rules() if rule.rule.startswith("/api/")]
        for rule in routes:
            method = "POST" if "POST" in rule.methods else "GET"
            self.assertEqual(self.client.open(rule.rule, method=method).status_code, 401, rule.rule)
        self.signup()
        self.csrf_token("/dashboard")
        for rule in routes:
            if "POST" in rule.methods:
                self.assertEqual(self.client.post(rule.rule, json={}).status_code, 403, rule.rule)

    def test_logout_revokes_session_and_idle_expiry(self):
        self.signup()
        token = self.csrf_token("/dashboard")
        with self.client.session_transaction() as state:
            previous = dict(state)
        self.client.post("/logout", data={"csrf_token": token})
        with self.client.session_transaction() as state:
            state.update(previous)
        self.assertEqual(self.client.get("/dashboard").location, "/login")
        token = self.csrf_token("/login")
        self.client.post("/login", data={**self.credentials, "csrf_token": token})
        with closing(sqlite3.connect(self.database)) as db:
            db.execute("UPDATE sessions SET expires=0")
            db.commit()
        self.assertEqual(self.client.get("/workspace").location, "/login")

    def test_account_lifecycle(self):
        for page in ("/dashboard", "/workspace"):
            self.assertEqual(self.client.get(page).location, "/login")

        self.signup()
        with closing(sqlite3.connect(self.database)) as connection:
            email, password_hash = connection.execute("SELECT email, password_hash FROM users").fetchone()
        self.assertEqual(email, "ravi@example.com")
        self.assertNotEqual(password_hash, self.credentials["password"])
        self.assertTrue(check_password_hash(password_hash, self.credentials["password"]))

        dashboard = self.client.get("/dashboard")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn(b"Ravi", dashboard.data)
        self.assertIn("no-store", dashboard.headers["Cache-Control"])
        self.assertEqual(self.client.get("/workspace").status_code, 200)
        self.assertEqual(self.client.get("/logout").status_code, 405)
        self.assertEqual(self.client.post("/logout").status_code, 400)
        token = self.csrf_token("/dashboard")
        response = self.client.post("/logout", data={"csrf_token": token})
        self.assertEqual(response.location, "/")
        self.assertEqual(self.client.get("/workspace").location, "/login")

        token = self.csrf_token("/login")
        form = {**self.credentials, "csrf_token": token}
        self.assertEqual(self.client.post("/login", data={**form, "password": "incorrect"}).status_code, 401)
        self.assertEqual(self.client.post("/login", data=form).location, "/dashboard")

    def test_signup_validates_csrf_and_unique_email(self):
        self.assertEqual(self.client.get("/api/meta").status_code, 401)
        self.assertEqual(self.client.post("/signup", data=self.credentials).status_code, 400)
        token = self.csrf_token("/signup")
        self.assertEqual(
            self.client.post("/signup", data={**self.credentials, "csrf_token": "無効"}).status_code,
            400,
        )
        self.assertEqual(
            self.client.post("/signup", data={**self.credentials, "csrf_token": token, "password": "short"}).status_code,
            400,
        )
        self.assertFalse(self.database.exists())
        self.signup()

        self.client = self.app.test_client()
        token = self.csrf_token("/signup")
        duplicate = {**self.credentials, "email": "ravi@example.com", "csrf_token": token}
        self.assertEqual(self.client.post("/signup", data=duplicate).status_code, 409)
        self.assertEqual(self.client.get("/dashboard").location, "/login")
