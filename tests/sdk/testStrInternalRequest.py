import os
import starkinfra
from uuid import uuid4
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrInternalRequest(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        requests = list(starkinfra.strinternalrequest.query(limit=5))
        self.assertTrue(len(requests) <= 5)

    def test_page(self):
        requests, cursor = starkinfra.strinternalrequest.page(limit=2)
        self.assertTrue(len(requests) <= 2)

    def test_get(self):
        requests = list(starkinfra.strinternalrequest.query(limit=1))
        if not requests:
            self.skipTest("no internal request in the sandbox")
        request = starkinfra.strinternalrequest.get(requests[0].id)
        self.assertEqual(requests[0].id, request.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        requests = starkinfra.strinternalrequest.create([starkinfra.StrInternalRequest(
            amount=100,
            external_id=str(uuid4()),
            sender_account_type="settlement",
            receiver_account_type="instant",
            description="Fund instant account",
            tags=["treasury"],
        )])
        self.assertEqual(1, len(requests))
        self.assertEqual("created", requests[0].status)


if __name__ == "__main__":
    main()
