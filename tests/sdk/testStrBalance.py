import os
import starkinfra
from unittest import TestCase, main, skipUnless


@skipUnless(os.environ.get("STR_SANDBOX") == "1", "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrBalance(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        balances = list(starkinfra.strbalance.query())
        self.assertTrue(len(balances) >= 1)
        for balance in balances:
            self.assertIsNotNone(balance.type)


if __name__ == "__main__":
    main()
