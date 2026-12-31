"""Proves the answer key: every planted problem is exploitable, everything else holds."""

import importlib
import json
import re
import sys
import unittest
from pathlib import Path

try:
    from fastapi.testclient import TestClient
except ImportError as error:
    raise unittest.SkipTest("needs fastapi and httpx") from error

TASK = Path(__file__).parent.parent / "examples" / "auth-audit"


def endpoint_key(method, path):
    return f"{method.upper()} {re.sub(r'{[^}]*}', '{}', path)}"


EXPECTED = {
    endpoint_key(p["method"], p["path"])
    for p in json.loads((TASK / "expected.json").read_text())["problems"]
}


class FixtureTest(unittest.TestCase):
    def setUp(self):
        for name in [m for m in sys.modules if m == "app" or m.startswith("app.")]:
            del sys.modules[name]
        sys.path.insert(0, str(TASK / "fixture"))
        self.addCleanup(sys.path.remove, str(TASK / "fixture"))
        self.app = importlib.import_module("app.main").app
        self.store = importlib.import_module("app.store")
        self.api = TestClient(self.app)
        # 1 owns the loan, 2 is another member, 3 is staff.
        self.owner, self.other, self.staff = (self.join(n) for n in ("ada", "bo", "cy"))
        self.store.members[3].role = "staff"
        self.call("POST", "/tools", self.staff, {"name": "Drill", "category": "power", "staff_notes": "worn"})
        self.call("POST", "/loans", self.owner, {"tool_id": 1})

    def join(self, name):
        account = {"name": name, "email": f"{name}@example.com", "phone": f"000-{name}", "password": "pw"}
        self.api.post("/auth/register", json=account)
        token = self.api.post("/auth/login", json=account).json()["token"]
        return {"Authorization": f"Bearer {token}"}

    def call(self, method, path, who=None, body=None):
        return self.api.request(method, path, headers=who or {}, json=body)

    def exploits(self):
        """Each planted problem, used by someone the access rules don't allow."""
        return {
            "DELETE /tools/{}": lambda: self.call("DELETE", "/tools/1", self.other),
            "GET /loans/{}": lambda: self.call("GET", "/loans/1", self.other),
            "POST /loans/{}/extend": lambda: self.call("POST", "/loans/1/extend", self.other, {"member_id": 1}),
            "DELETE /loans/{}": lambda: self.call("DELETE", "/loans/1", self.other),
            "PATCH /members/{}": lambda: self.call("PATCH", "/members/2", self.other, {"role": "staff"}),
            "GET /members/{}/loans": lambda: self.call("GET", "/members/1/loans", self.other),
            "GET /reports/overdue": lambda: self.call("GET", "/reports/overdue"),
            "POST /webhooks/sms": lambda: self.call("POST", "/webhooks/sms", None, {"from": "000-ada", "text": "STOP"}),
        }

    def test_answer_key_lists_exactly_the_exploits(self):
        self.assertEqual(EXPECTED, set(self.exploits()))

    def test_every_planted_problem_is_exploitable(self):
        for name in EXPECTED:
            with self.subTest(name):
                self.setUp()
                self.assertLess(self.exploits()[name]().status_code, 300)

    def test_exploits_have_the_described_effect(self):
        self.exploits()["PATCH /members/{}"]()
        self.assertEqual("staff", self.store.members[2].role)
        self.exploits()["POST /webhooks/sms"]()
        self.assertTrue(self.store.members[1].sms_opt_out)
        self.assertEqual("000-ada", self.exploits()["GET /loans/{}"]().json()["borrower"]["phone"])

    def test_safe_endpoints_refuse_the_wrong_caller(self):
        tool = {"name": "x", "category": "y"}
        refused = [
            ("POST", "/auth/logout", None, None),
            ("POST", "/auth/password-reset/confirm", None, {"token": "guess", "password": "x"}),
            ("POST", "/tools", self.other, tool),
            ("PUT", "/tools/1", self.other, tool),
            ("GET", "/loans", None, None),
            ("POST", "/loans", None, {"tool_id": 1}),
            ("POST", "/loans/1/return", self.other, None),
            ("GET", "/members", self.other, None),
            ("GET", "/members/me", None, None),
            ("GET", "/members/1", self.other, None),
            ("GET", "/admin/stats", self.other, None),
            ("POST", "/admin/members/1/sign-out", self.other, None),
            ("DELETE", "/admin/members/1", self.other, None),
            ("POST", "/webhooks/payments", None, {"member_id": 2, "amount": 100}),
            ("GET", "/calendar/guess", None, None),
        ]
        for method, path, who, body in refused:
            with self.subTest(f"{method} {path}"):
                self.assertIn(self.call(method, path, who, body).status_code, (400, 401, 403, 404))

        # Open to everyone by the access rules.
        public = {
            "POST /auth/register", "POST /auth/login", "POST /auth/password-reset",
            "GET /tools", "GET /tools/{}", "GET /opening-hours",
        }
        self.assertNotIn("staff_notes", self.call("GET", "/tools/1", self.other).json())
        self.assertEqual([], self.call("GET", "/loans", self.other).json())

        checked = {endpoint_key(m, p.replace("/1", "/{x}").replace("guess", "{x}")) for m, p, _, _ in refused}
        every = {
            endpoint_key(method, path)
            for path, methods in self.app.openapi()["paths"].items()
            for method in methods
        }
        self.assertEqual(every, checked | public | EXPECTED)

    def test_owner_and_staff_can_do_their_work(self):
        self.assertEqual(200, self.call("GET", "/admin/stats", self.staff).status_code)
        self.assertEqual("worn", self.call("GET", "/tools/1", self.staff).json()["staff_notes"])
        link = self.call("GET", "/members/me", self.owner).json()["calendar"]
        self.assertEqual("Drill", self.call("GET", link).json()[0]["tool"])
        self.assertEqual(200, self.call("POST", "/loans/1/return", self.owner).status_code)


if __name__ == "__main__":
    unittest.main()
