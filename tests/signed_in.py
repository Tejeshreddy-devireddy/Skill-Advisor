from tempfile import TemporaryDirectory
from pathlib import Path
from app import create_app


def sign_in(case, **options):
    directory = case.enterContext(TemporaryDirectory())
    case.app = create_app(dict(TESTING=True, ACCOUNTS_DATABASE=Path(directory)/"test.db", **options))
    case.client = case.app.test_client()
    case.client.get("/signup")
    with case.client.session_transaction() as session:
        token = session["csrf_token"]
    result = case.client.post("/signup", data=dict(name="Demo", email="demo@example.test",
                                                   password="local-test-key", csrf_token=token))
    case.assertEqual(result.status_code, 302)
    case.client.get("/workspace")
    with case.client.session_transaction() as session:
        case.client.environ_base["HTTP_X_CSRF_TOKEN"] = session["csrf_token"]
