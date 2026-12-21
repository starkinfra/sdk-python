import os
import starkinfra
from uuid import uuid4
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrJudicialRequest(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject, bank_code
        starkinfra.user = exampleProject
        cls.bankCode = bank_code

    def test_query(self):
        requests = list(starkinfra.strjudicialrequest.query(limit=5))
        self.assertTrue(len(requests) <= 5)

    def test_page(self):
        requests, cursor = starkinfra.strjudicialrequest.page(limit=2)
        self.assertTrue(len(requests) <= 2)

    def test_get(self):
        requests = list(starkinfra.strjudicialrequest.query(limit=1))
        if not requests:
            self.skipTest("no judicial request in the sandbox")
        request = starkinfra.strjudicialrequest.get(requests[0].id)
        self.assertEqual(requests[0].id, request.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        requests = starkinfra.strjudicialrequest.create([starkinfra.StrJudicialRequest(
            amount=100,
            external_id=str(uuid4()),
            reconciliation_id="0001234567890",
            sender_name="Jamie Lannister",
            sender_tax_id="012.345.678-90",
            receiver_bank_code=self.bankCode,
            sender_account_number="76543-8",
            sender_branch_code="1234",
            sender_account_type="checking",
            description="Court order 0001234",
            tags=["court-order"],
        )])
        self.assertEqual(1, len(requests))
        self.assertEqual("created", requests[0].status)


if __name__ == "__main__":
    main()
