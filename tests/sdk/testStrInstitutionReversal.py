import os
import starkinfra
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"
reversalAmount = 100


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrInstitutionReversal(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        reversals = list(starkinfra.strinstitutionreversal.query(limit=5))
        self.assertTrue(len(reversals) <= 5)

    def test_page(self):
        reversals, cursor = starkinfra.strinstitutionreversal.page(limit=2)
        self.assertTrue(len(reversals) <= 2)

    def test_get(self):
        reversals = list(starkinfra.strinstitutionreversal.query(limit=1))
        if not reversals:
            self.skipTest("no institution reversal in the sandbox")
        reversal = starkinfra.strinstitutionreversal.get(reversals[0].id)
        self.assertEqual(reversals[0].id, reversal.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        requestId = os.environ.get("STR_SANDBOX_RECEIVED_INSTITUTION_REQUEST_ID")
        if not requestId:
            self.skipTest("set STR_SANDBOX_RECEIVED_INSTITUTION_REQUEST_ID to the id of a received institution request")
        request = starkinfra.strinstitutionrequest.get(requestId)
        self.assertEqual("in", request.flow, "the institution request must be received by the institution")
        self.assertEqual("success", request.status, "the institution request must be settled")
        self.assertGreaterEqual(request.amount, reversalAmount, "the institution request must cover the reversal")
        existing = list(starkinfra.strinstitutionreversal.query(end_to_end_ids=[request.end_to_end_id], limit=1))
        self.assertEqual([], existing, "the institution request must not be reversed yet")
        externalId = "str-institution-reversal-test-{}".format(request.id)
        reversals = starkinfra.strinstitutionreversal.create([starkinfra.StrInstitutionReversal(
            amount=reversalAmount,
            external_id=externalId,
            end_to_end_id=request.end_to_end_id,
            reason="invalidAccount",
            description="Wrong account",
            tags=["reversals"],
        )])
        self.assertEqual(1, len(reversals))
        self.assertEqual("created", reversals[0].status)
        self.assertEqual(reversalAmount, reversals[0].amount)
        self.assertEqual(request.end_to_end_id, reversals[0].end_to_end_id)
        self.assertEqual(externalId, reversals[0].external_id)


if __name__ == "__main__":
    main()
