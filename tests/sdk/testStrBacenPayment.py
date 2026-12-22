import os
import starkinfra
from datetime import timedelta
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrBacenPayment(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        payments = list(starkinfra.strbacenpayment.query(limit=5))
        self.assertTrue(len(payments) <= 5)

    def test_page(self):
        payments, cursor = starkinfra.strbacenpayment.page(limit=2)
        self.assertTrue(len(payments) <= 2)

    def test_get(self):
        payments = list(starkinfra.strbacenpayment.query(limit=1))
        if not payments:
            self.skipTest("no Bacen payment in the sandbox")
        payment = starkinfra.strbacenpayment.get(payments[0].id)
        self.assertEqual(payments[0].id, payment.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        requestId = os.environ.get("STR_SANDBOX_BACEN_PAYMENT_REQUEST_ID")
        if not requestId:
            self.skipTest("set STR_SANDBOX_BACEN_PAYMENT_REQUEST_ID to the id of a Bacen payment request of the sandbox participant")
        request = starkinfra.strbacenpaymentrequest.get(requestId)
        self.assertEqual("created", request.status, "the Bacen payment request must be open for payment")
        # No filter finds payments by original_end_to_end_id, so scan those created since the request arrived.
        since = request.created.date() - timedelta(days=1)
        existing = next((
            payment for payment in starkinfra.strbacenpayment.query(after=since)
            if payment.original_end_to_end_id == request.end_to_end_id
        ), None)
        if existing is not None:
            self.fail("the Bacen payment request already has payment {} ({})".format(existing.id, existing.status))
        externalId = "str-bacen-payment-test-{}".format(request.id)
        payments = starkinfra.strbacenpayment.create([starkinfra.StrBacenPayment(
            amount=request.amount,
            original_end_to_end_id=request.end_to_end_id,
            external_id=externalId,
            description="Bacen payment test",
            tags=["bacen-payments"],
        )])
        self.assertEqual(1, len(payments))
        self.assertEqual("created", payments[0].status)
        self.assertEqual(request.amount, payments[0].amount)
        self.assertEqual(request.end_to_end_id, payments[0].original_end_to_end_id)
        self.assertEqual(externalId, payments[0].external_id)


if __name__ == "__main__":
    main()
