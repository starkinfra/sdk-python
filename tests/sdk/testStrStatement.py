import os
import starkinfra
from datetime import datetime, timedelta, timezone
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrStatement(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        statements = list(starkinfra.strstatement.query(limit=5))
        self.assertTrue(len(statements) <= 5)

    def test_page(self):
        statements, cursor = starkinfra.strstatement.page(limit=2)
        self.assertTrue(len(statements) <= 2)

    def test_get(self):
        statements = list(starkinfra.strstatement.query(limit=1))
        if not statements:
            self.skipTest("no statement in the sandbox")
        statement = starkinfra.strstatement.get(statements[0].id)
        self.assertEqual(statements[0].id, statement.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        # the previous UTC day is never past the API's end-of-day cap, at any hour
        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)
        after = today - timedelta(days=1)
        statement = starkinfra.strstatement.create(starkinfra.StrStatement(
            type="settlement",
            after=after,
            before=after + timedelta(hours=23, minutes=59, seconds=59),
        ))
        self.assertIsInstance(statement, starkinfra.StrStatement)
        self.assertEqual("created", statement.status)


if __name__ == "__main__":
    main()
