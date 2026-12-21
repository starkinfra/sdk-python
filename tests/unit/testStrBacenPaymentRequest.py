import starkinfra
from datetime import datetime
from unittest import TestCase, main
from unittest.mock import patch
from requests import Timeout
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrBacenPaymentRequest
from tests.unit.transport import (
    endpoint,
    exampleUser,
    fakeResponse,
    fixture,
    parameters,
    sandboxBase,
)


slug = "str-bacen-payment-request"
resourceUrl = sandboxBase + slug

attributeParameters = [
    "id", "amount", "bacen_id", "end_to_end_id", "reference_id", "reference_tax_id", "due", "description",
    "reason", "account_number", "account_type", "branch_code", "bank_code", "tax_id", "status", "created",
    "updated",
]

filterParameters = ["limit", "after", "before", "status", "ids", "end_to_end_ids"]

filters = {
    "limit": 10,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "status": ["created"],
    "ids": ["1"],
    "end_to_end_ids": ["SLB1"],
}

camelFilters = {
    "limit": ["10"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "status": ["created"],
    "ids": ["1"],
    "endToEndIds": ["SLB1"],
}

logFilterParameters = ["limit", "after", "before", "types", "request_ids"]

logFilters = {
    "limit": 5,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "types": ["created"],
    "request_ids": ["1", "2"],
}

camelLogFilters = {
    "limit": ["5"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "types": ["created"],
    "requestIds": ["1,2"],
}


class TestStrBacenPaymentRequestSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrBacenPaymentRequest), attributeParameters)
        self.assertEqual(parameters(starkinfra.strbacenpaymentrequest.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strbacenpaymentrequest.query), filterParameters + ["user"])
        self.assertEqual(
            parameters(starkinfra.strbacenpaymentrequest.page),
            ["cursor"] + filterParameters + ["user"],
        )

    def test_log_parameters_keep_the_documented_order(self):
        log = starkinfra.strbacenpaymentrequest.log
        self.assertEqual(
            parameters(starkinfra.strbacenpaymentrequest.Log),
            ["id", "request", "type", "errors", "created"],
        )
        self.assertEqual(parameters(log.get), ["id", "user"])
        self.assertEqual(parameters(log.query), logFilterParameters + ["user"])
        self.assertEqual(parameters(log.page), ["cursor"] + logFilterParameters + ["user"])

    def test_bacen_payment_request_has_no_create(self):
        self.assertFalse(hasattr(starkinfra.strbacenpaymentrequest, "create"))


class TestStrBacenPaymentRequestRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-bacen-payment-request"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strbacenpaymentrequest.query(user=self.user, **filters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strbacenpaymentrequest.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)

    def test_get_parses_every_documented_attribute(self):
        body = fixture(slug, "GET /v2/str-bacen-payment-request/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            request = starkinfra.strbacenpaymentrequest.get("5981626624917504", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/5981626624917504")
        for key, value in body["request"].items():
            if key in ("due", "created", "updated"):
                continue
            self.assertEqual(getattr(request, camel_to_snake(key)), value, key)
        self.assertEqual(request.due, datetime(2022, 1, 10, 23, 59, 59, 999999))
        self.assertEqual(request.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(request.updated, datetime(2022, 1, 1, 0, 0, 0))
        self.assertIsInstance(request.amount, int)

    def test_bacen_payment_request_parses_due_as_datetime(self):
        body = fixture(slug, "GET /v2/str-bacen-payment-request/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            request = starkinfra.strbacenpaymentrequest.get("5981626624917504", user=self.user)
        self.assertIsInstance(request.due, datetime)
        self.assertEqual(request.due, datetime(2022, 1, 10, 23, 59, 59, 999999))

    def test_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/str-bacen-payment-request")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            requests, cursor = starkinfra.strbacenpaymentrequest.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([request.id for request in requests], ["5981626624917504"])

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strbacenpaymentrequest.get("5981626624917504", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strbacenpaymentrequest.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidPermission", "message": "Permission denied"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strbacenpaymentrequest.log.get("5718398139318272", user=self.user)
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


class TestStrBacenPaymentRequestLog(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_log_get_parses_the_snapshot_into_a_str_bacen_payment_request(self):
        body = fixture(slug, "GET /v2/str-bacen-payment-request/log/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strbacenpaymentrequest.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertIsInstance(log.request, StrBacenPaymentRequest)
        self.assertEqual(log.request.end_to_end_id, "SLB20220101000000007")
        self.assertEqual(log.request.due, datetime(2022, 1, 10, 23, 59, 59, 999999))
        self.assertEqual(log.type, "created")
        self.assertEqual(log.errors, [])
        self.assertEqual(log.created, datetime(2022, 1, 1, 0, 0, 2))

    def test_failed_log_keeps_each_error_code_and_message(self):
        # the API reference shows no request log with errors: this pins only that each error keeps its code and message
        body = fixture(slug, "GET /v2/str-bacen-payment-request/log/:id")
        body["log"]["type"] = "canceled"
        body["log"]["errors"] = [{"code": "invalidAccountNumber", "message": "Account number does not exist"}]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strbacenpaymentrequest.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertEqual(log.type, "canceled")
        self.assertEqual(log.errors, [{"code": "invalidAccountNumber", "message": "Account number does not exist"}])
        self.assertEqual(log.errors[0]["code"], "invalidAccountNumber")
        self.assertEqual(log.errors[0]["message"], "Account number does not exist")

    def test_log_query_and_page_send_every_filter(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-bacen-payment-request/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            logs = list(starkinfra.strbacenpaymentrequest.log.query(user=self.user, **logFilters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelLogFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIsInstance(logs[0].request, StrBacenPaymentRequest)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strbacenpaymentrequest.log.page(cursor="abc", user=self.user, **logFilters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelLogFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIn("requestIds=1%2C2", sent.call_args.kwargs["url"])


if __name__ == "__main__":
    main()
