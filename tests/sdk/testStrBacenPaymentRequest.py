import os
import starkinfra
from unittest import TestCase, main, skipUnless


@skipUnless(os.environ.get("STR_SANDBOX") == "1", "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrBacenPaymentRequest(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        requests = list(starkinfra.strbacenpaymentrequest.query(limit=5))
        self.assertTrue(len(requests) <= 5)

    def test_page(self):
        requests, cursor = starkinfra.strbacenpaymentrequest.page(limit=2)
        self.assertTrue(len(requests) <= 2)

    def test_get(self):
        requests = list(starkinfra.strbacenpaymentrequest.query(limit=1))
        if not requests:
            self.skipTest("no Bacen payment request in the sandbox")
        request = starkinfra.strbacenpaymentrequest.get(requests[0].id)
        self.assertEqual(requests[0].id, request.id)


if __name__ == "__main__":
    main()
