import starkinfra
from json import loads
from datetime import datetime
from unittest import TestCase, main
from unittest.mock import patch
from requests import Timeout
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrBacenPayment
from tests.unit.transport import (
    camelFilters,
    endpoint,
    exampleUser,
    fakeResponse,
    filters,
    fixture,
    parameters,
    sandboxBase,
)


slug = "str-bacen-payment"
resourceUrl = sandboxBase + slug

requiredParameters = ["amount", "original_end_to_end_id", "external_id"]

attributeParameters = [
    "description", "tags", "id", "bacen_id", "end_to_end_id", "status", "created", "updated",
]

filterParameters = ["limit", "after", "before", "status", "ids", "end_to_end_ids", "external_ids", "tags"]

logFilterParameters = ["limit", "after", "before", "types", "payment_ids"]

logFilters = {
    "limit": 5,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "types": ["success"],
    "payment_ids": ["1", "2"],
}

camelLogFilters = {
    "limit": ["5"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "types": ["success"],
    "paymentIds": ["1,2"],
}


def examplePaymentKwargs():
    return {
        "amount": 12050,
        "original_end_to_end_id": "SLB20220101000000007",
        "external_id": "my-bacen-payment-1",
    }


class TestStrBacenPaymentSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrBacenPayment), requiredParameters + attributeParameters)
        self.assertEqual(parameters(starkinfra.strbacenpayment.create), ["payments", "user"])
        self.assertEqual(parameters(starkinfra.strbacenpayment.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strbacenpayment.query), filterParameters + ["user"])
        self.assertEqual(parameters(starkinfra.strbacenpayment.page), ["cursor"] + filterParameters + ["user"])

    def test_log_parameters_keep_the_documented_order(self):
        log = starkinfra.strbacenpayment.log
        self.assertEqual(parameters(starkinfra.strbacenpayment.Log), ["id", "payment", "type", "errors", "created"])
        self.assertEqual(parameters(log.get), ["id", "user"])
        self.assertEqual(parameters(log.query), logFilterParameters + ["user"])
        self.assertEqual(parameters(log.page), ["cursor"] + logFilterParameters + ["user"])


class TestStrBacenPaymentCreate(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_create_sends_the_documented_body(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-bacen-payment"))
        payment = StrBacenPayment(
            description="STR fee",
            tags=["fees"],
            **examplePaymentKwargs()
        )
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            payments = starkinfra.strbacenpayment.create([payment], user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {"payments": [{
            "amount": 12050,
            "originalEndToEndId": "SLB20220101000000007",
            "externalId": "my-bacen-payment-1",
            "description": "STR fee",
            "tags": ["fees"],
        }]})
        self.assertEqual(len(payments), 1)
        self.assertIsInstance(payments[0], StrBacenPayment)
        self.assertEqual(payments[0].status, "created")

    def test_create_is_signed_and_targets_the_infra_sandbox(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-bacen-payment"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strbacenpayment.create([StrBacenPayment(**examplePaymentKwargs())], user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_optional_fields_are_not_sent_when_omitted(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-bacen-payment"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strbacenpayment.create([StrBacenPayment(**examplePaymentKwargs())], user=self.user)
        body = loads(sent.call_args.kwargs["data"])["payments"][0]
        self.assertNotIn("description", body)
        self.assertNotIn("tags", body)

    def test_amount_is_sent_as_it_arrives(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-bacen-payment"))
        kwargs = examplePaymentKwargs()
        kwargs["amount"] = 1500.5
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strbacenpayment.create([StrBacenPayment(**kwargs)], user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"])["payments"][0]["amount"], 1500.5)

    def test_create_failures_are_not_input_errors(self):
        payment = StrBacenPayment(**examplePaymentKwargs())
        with patch("starkcore.utils.rest.post", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strbacenpayment.create([payment], user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.post", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.strbacenpayment.create([payment], user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)

    def test_api_errors_raise_input_errors(self):
        body = {"errors": [{"code": "repeatedExternalId", "message": "External id already used"}]}
        with patch("starkcore.utils.rest.post", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strbacenpayment.create([StrBacenPayment(**examplePaymentKwargs())], user=self.user)
        self.assertEqual(context.exception.errors[0].code, "repeatedExternalId")


class TestStrBacenPaymentRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-bacen-payment"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strbacenpayment.query(user=self.user, **filters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strbacenpayment.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)

    def test_get_parses_every_documented_attribute(self):
        body = fixture(slug, "GET /v2/str-bacen-payment/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            payment = starkinfra.strbacenpayment.get("6755684520968192", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/6755684520968192")
        for key, value in body["payment"].items():
            if key in ("created", "updated"):
                continue
            self.assertEqual(getattr(payment, camel_to_snake(key)), value, key)
        self.assertEqual(payment.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(payment.updated, datetime(2022, 1, 1, 0, 0, 2))
        self.assertIsInstance(payment.amount, int)

    def test_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/str-bacen-payment")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            payments, cursor = starkinfra.strbacenpayment.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([payment.id for payment in payments], ["6755684520968192"])

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strbacenpayment.get("6755684520968192", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strbacenpayment.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidPermission", "message": "Permission denied"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strbacenpayment.log.get("5718398139318272", user=self.user)
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


class TestStrBacenPaymentLog(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_log_get_parses_the_snapshot_into_a_str_bacen_payment(self):
        body = fixture(slug, "GET /v2/str-bacen-payment/log/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strbacenpayment.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertIsInstance(log.payment, StrBacenPayment)
        self.assertEqual(log.payment.external_id, "my-bacen-payment-1")
        self.assertEqual(log.payment.original_end_to_end_id, "SLB20220101000000007")
        self.assertEqual(log.type, "success")
        self.assertEqual(log.errors, [])
        self.assertEqual(log.created, datetime(2022, 1, 1, 0, 0, 2))

    def test_failed_log_keeps_each_error_code_and_message(self):
        body = fixture(slug, "GET /v2/str-bacen-payment/log/:id")
        body["log"]["type"] = "failed"
        body["log"]["errors"] = [{"code": "invalidAccountNumber", "message": "Account number does not exist"}]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strbacenpayment.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertEqual(log.type, "failed")
        self.assertEqual(log.errors, [{"code": "invalidAccountNumber", "message": "Account number does not exist"}])
        self.assertEqual(log.errors[0]["code"], "invalidAccountNumber")
        self.assertEqual(log.errors[0]["message"], "Account number does not exist")

    def test_log_query_and_page_send_every_filter(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-bacen-payment/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            logs = list(starkinfra.strbacenpayment.log.query(user=self.user, **logFilters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelLogFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIsInstance(logs[0].payment, StrBacenPayment)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strbacenpayment.log.page(cursor="abc", user=self.user, **logFilters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelLogFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIn("paymentIds=1%2C2", sent.call_args.kwargs["url"])

    def test_bacen_payment_log_query_uses_payment_ids(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-bacen-payment/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strbacenpayment.log.query(payment_ids=["1"], user=self.user))
        query = parse_qs(urlsplit(sent.call_args.kwargs["url"]).query)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertEqual(query["paymentIds"], ["1"])
        self.assertNotIn("requestIds", query)


if __name__ == "__main__":
    main()
