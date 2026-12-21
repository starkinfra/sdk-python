import os
import starkinfra
from uuid import uuid4
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrExternalRequest(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject, bank_code
        starkinfra.user = exampleProject
        cls.bankCode = bank_code

    def test_query(self):
        requests = list(starkinfra.strexternalrequest.query(limit=5))
        self.assertTrue(len(requests) <= 5)

    def test_page(self):
        requests, cursor = starkinfra.strexternalrequest.page(limit=2)
        self.assertTrue(len(requests) <= 2)

    def test_get(self):
        requests = list(starkinfra.strexternalrequest.query(limit=1))
        if not requests:
            self.skipTest("no external request in the sandbox")
        request = starkinfra.strexternalrequest.get(requests[0].id)
        self.assertEqual(requests[0].id, request.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        requests = starkinfra.strexternalrequest.create([starkinfra.StrExternalRequest(
            amount=100,
            external_id=str(uuid4()),
            bank_code=self.bankCode,
            account_number="12345-6",
            branch_code="0001",
            account_type="checking",
            name="Stark Bank S.A.",
            tax_id="20.018.183/0001-80",
            description="Treasury withdrawal",
            tags=["treasury"],
        )])
        self.assertEqual(1, len(requests))
        self.assertEqual("created", requests[0].status)


if __name__ == "__main__":
    main()
