import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch


class DirectoryTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "test.db")
        with patch.dict(os.environ, CALLER_DEMO_DB=path):
            import app
        previous = app.DATABASE
        self.addCleanup(setattr, app, "DATABASE", previous)
        app.DATABASE = path
        app.init_database()
        self.client = app.app.test_client()

    def test_match(self):
        result = self.client.get("/api/caller/+91-00000-00100")
        self.assertTrue(result.json["found"])
        self.assertIn("unconfirmed", result.json["verification_status"])
        self.assertEqual(result.headers["Cache-Control"], "no-store")

    def test_input(self):
        for prefix in ("/incoming/", "/api/caller/"):
            for value in ("abcd", "123", "１"*10):
                self.assertEqual(self.client.get(prefix + value).status_code, 400)

    def test_read_only(self):
        for url in ("/add-number", "/delete-number/1"):
            self.assertEqual(self.client.post(url).status_code, 403)
        self.assertEqual(self.client.get("/manage-numbers").json["mode"], "read-only demo")

    def test_history(self):
        for i in range(7):
            self.assertEqual(self.client.get("/incoming/000000000" + str(i)).status_code, 200)
        self.assertEqual(self.client.get("/api/test-history").json, {"total_calls_saved":5})
        self.assertEqual(self.client.get("/api/recent-calls").json["calls"][0]["phone_number"], "0000000006")
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_demo(self):
        self.assertIn(b"Identity unconfirmed", self.client.get("/incoming/0000000100").data)
        self.assertFalse(self.client.get("/api/caller/0000000000").json["found"])

    def test_legacy_records_untouched(self):
        import app
        from contextlib import closing
        with closing(app.get_connection()) as db:
            db.execute("CREATE TABLE call_history (id INTEGER)")
            db.execute("INSERT INTO call_history VALUES (42)")
            db.commit()
            self.client.get("/incoming/0000000100")
            self.assertEqual(db.execute("SELECT id FROM call_history").fetchone()[0], 42)

    def test_home_links(self):
        import re
        for path in re.findall(r'href="(/incoming/[0-9]+)"', self.client.get("/").text):
            self.assertEqual(self.client.get(path).status_code, 200)
