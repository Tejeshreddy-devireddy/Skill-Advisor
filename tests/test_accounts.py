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
        self.assertEqual(self.client.get("/api/meta").status_code, 200)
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
