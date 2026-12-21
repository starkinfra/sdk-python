import starkinfra
from datetime import datetime
from requests import Timeout
from unittest import TestCase, main
from unittest.mock import patch
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrBalance
from tests.unit.transport import (
    exampleUser,
    fakeResponse,
    fixture,
    parameters,
    sandboxBase,
)


slug = "str-balance"
resourceUrl = sandboxBase + slug


class TestStrBalanceSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrBalance), ["id", "amount", "type", "currency", "updated"])
        self.assertEqual(parameters(starkinfra.strbalance.query), ["user"])

    def test_balance_has_no_create_and_no_log(self):
        self.assertFalse(hasattr(starkinfra.strbalance, "create"))
        self.assertFalse(hasattr(starkinfra.strbalance, "log"))


class TestStrBalanceRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_balance_query_yields_every_balance_type(self):
        body = fixture(slug, "GET /v2/str-balance")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            balances = list(starkinfra.strbalance.query(user=self.user))
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertEqual([balance.type for balance in balances], ["settlement", "electronic"])
        for balance, item in zip(balances, body["balances"]):
            self.assertIsInstance(balance, StrBalance)
            for key, value in item.items():
                if key == "updated":
                    continue
                self.assertEqual(getattr(balance, camel_to_snake(key)), value, key)
            self.assertEqual(balance.updated, datetime(2022, 1, 1, 0, 0, 0))
            self.assertIsInstance(balance.amount, int)

    def test_balance_query_stops_without_cursor(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-balance"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strbalance.query(user=self.user))
        self.assertEqual(sent.call_count, 1)

    def test_balance_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                list(starkinfra.strbalance.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strbalance.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)
        body = {"errors": [{"code": "invalidPermission", "message": "Permission denied"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                list(starkinfra.strbalance.query(user=self.user))
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


if __name__ == "__main__":
    main()
