import os
import starkinfra
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"
reversalAmount = 100


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrTedReversal(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        reversals = list(starkinfra.strtedreversal.query(limit=5))
        self.assertTrue(len(reversals) <= 5)

    def test_page(self):
        reversals, cursor = starkinfra.strtedreversal.page(limit=2)
        self.assertTrue(len(reversals) <= 2)

    def test_get(self):
        reversals = list(starkinfra.strtedreversal.query(limit=1))
        if not reversals:
            self.skipTest("no TED reversal in the sandbox")
        reversal = starkinfra.strtedreversal.get(reversals[0].id)
        self.assertEqual(reversals[0].id, reversal.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        tedId = os.environ.get("STR_SANDBOX_RECEIVED_TED_ID")
        if not tedId:
            self.skipTest("set STR_SANDBOX_RECEIVED_TED_ID to the id of a TED the sandbox participant received")
        ted = starkinfra.strtedrequest.get(tedId)
        self.assertEqual("in", ted.flow, "the TED must be received by the institution")
        self.assertEqual("success", ted.status, "the TED must be settled")
        self.assertGreaterEqual(ted.amount, reversalAmount, "the TED must cover the reversal")
        existing = list(starkinfra.strtedreversal.query(end_to_end_ids=[ted.end_to_end_id], limit=1))
        self.assertEqual([], existing, "the TED must not be reversed yet")
        externalId = "str-ted-reversal-test-{}".format(ted.id)
        reversals = starkinfra.strtedreversal.create([starkinfra.StrTedReversal(
            amount=reversalAmount,
            external_id=externalId,
            end_to_end_id=ted.end_to_end_id,
            reason="invalidAccount",
            description="Wrong account",
            tags=["reversals"],
        )])
        self.assertEqual(1, len(reversals))
        self.assertEqual("created", reversals[0].status)
        self.assertEqual(reversalAmount, reversals[0].amount)
        self.assertEqual(ted.end_to_end_id, reversals[0].end_to_end_id)
        self.assertEqual(externalId, reversals[0].external_id)


if __name__ == "__main__":
    main()
