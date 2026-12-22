import starkinfra
from unittest import TestCase, main
from tests.utils.user import exampleProject, exampleApiClient


starkinfra.user = exampleProject


class TestPixBalanceGet(TestCase):

    def test_success(self):
        pix_balance = starkinfra.pixbalance.get(user=exampleProject)
        print(pix_balance)
        self.assertIsInstance(pix_balance.amount, int)


class TestPixBalanceGetWithApiClient(TestCase):

    def test_success(self):
        if exampleApiClient is None:
            self.skipTest("no ApiClient credentials in the environment")
        pix_balance = starkinfra.pixbalance.get(user=exampleApiClient)
        self.assertIsInstance(pix_balance.amount, int)


if __name__ == '__main__':
    main()
