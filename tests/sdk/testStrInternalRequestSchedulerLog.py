import os
import starkinfra
from unittest import TestCase, main, skipUnless


@skipUnless(os.environ.get("STR_SANDBOX") == "1", "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrInternalRequestSchedulerLog(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        logs = list(starkinfra.strinternalrequestscheduler.log.query(limit=5))
        self.assertTrue(len(logs) <= 5)

    def test_page(self):
        logs, cursor = starkinfra.strinternalrequestscheduler.log.page(limit=2)
        self.assertTrue(len(logs) <= 2)

    def test_get(self):
        logs = list(starkinfra.strinternalrequestscheduler.log.query(limit=1))
        if not logs:
            self.skipTest("no scheduler log in the sandbox")
        log = starkinfra.strinternalrequestscheduler.log.get(id=logs[0].id)
        self.assertEqual(logs[0].id, log.id)


if __name__ == "__main__":
    main()
