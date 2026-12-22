import os
import starkinfra
from uuid import uuid4
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrTedRequest(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject, bank_code
        starkinfra.user = exampleProject
        cls.bankCode = bank_code

    def test_query(self):
        requests = list(starkinfra.strtedrequest.query(limit=5))
        self.assertTrue(len(requests) <= 5)

    def test_page(self):
        requests, cursor = starkinfra.strtedrequest.page(limit=2)
        self.assertTrue(len(requests) <= 2)

    def test_get(self):
        requests = list(starkinfra.strtedrequest.query(limit=1))
        if not requests:
            self.skipTest("no TED request in the sandbox")
        request = starkinfra.strtedrequest.get(requests[0].id)
        self.assertEqual(requests[0].id, request.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        requests = starkinfra.strtedrequest.create([starkinfra.StrTedRequest(
            amount=100,
            external_id=str(uuid4()),
            sender_account_number="76543-8",
            sender_branch_code="1234",
            sender_account_type="checking",
            sender_name="Jamie Lannister",
            sender_tax_id="012.345.678-90",
            receiver_bank_code=self.bankCode,
            receiver_account_number="12345-6",
            receiver_branch_code="0001",
            receiver_account_type="checking",
            receiver_name="Arya Stark",
            receiver_tax_id="123.456.789-09",
            description="Invoice 1234",
            tags=["invoice-1234"],
        )])
        self.assertEqual(1, len(requests))
        self.assertEqual("created", requests[0].status)


if __name__ == "__main__":
    main()
