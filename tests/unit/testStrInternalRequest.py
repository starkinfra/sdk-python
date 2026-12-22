import starkinfra
from json import loads
from datetime import datetime
from unittest import TestCase, main
from unittest.mock import patch
from requests import Timeout
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrInternalRequest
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


slug = "str-internal-request"
resourceUrl = sandboxBase + slug

requiredParameters = [
    "amount", "external_id", "sender_account_type", "receiver_account_type",
]

attributeParameters = [
    "description", "tags", "id", "status", "bacen_id", "end_to_end_id", "flow", "bank_code", "created", "updated",
]

filterParameters = ["limit", "after", "before", "status", "ids", "end_to_end_ids", "external_ids", "tags"]

logFilterParameters = ["limit", "after", "before", "types", "request_ids"]

logFilters = {
    "limit": 5,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "types": ["success"],
    "request_ids": ["1", "2"],
}

camelLogFilters = {
    "limit": ["5"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "types": ["success"],
    "requestIds": ["1,2"],
}


def exampleRequestKwargs():
    return {
        "amount": 1000000,
        "external_id": "my-internal-1",
        "sender_account_type": "settlement",
        "receiver_account_type": "instant",
    }


class TestStrInternalRequestSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrInternalRequest), requiredParameters + attributeParameters)
        self.assertEqual(parameters(starkinfra.strinternalrequest.create), ["requests", "user"])
        self.assertEqual(parameters(starkinfra.strinternalrequest.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strinternalrequest.query), filterParameters + ["user"])
        self.assertEqual(parameters(starkinfra.strinternalrequest.page), ["cursor"] + filterParameters + ["user"])

    def test_log_parameters_keep_the_documented_order(self):
        log = starkinfra.strinternalrequest.log
        self.assertEqual(parameters(starkinfra.strinternalrequest.Log), ["id", "request", "type", "errors", "created"])
        self.assertEqual(parameters(log.get), ["id", "user"])
        self.assertEqual(parameters(log.query), logFilterParameters + ["user"])
        self.assertEqual(parameters(log.page), ["cursor"] + logFilterParameters + ["user"])


class TestStrInternalRequestCreate(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_create_sends_the_documented_body(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request"))
        request = StrInternalRequest(
            description="Fund instant account",
            tags=["treasury"],
            **exampleRequestKwargs()
        )
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            requests = starkinfra.strinternalrequest.create([request], user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {"requests": [{
            "amount": 1000000,
            "externalId": "my-internal-1",
            "senderAccountType": "settlement",
            "receiverAccountType": "instant",
            "description": "Fund instant account",
            "tags": ["treasury"],
        }]})
        self.assertEqual(len(requests), 1)
        self.assertIsInstance(requests[0], StrInternalRequest)
        self.assertEqual(requests[0].status, "created")

    def test_create_is_signed_and_targets_the_infra_sandbox(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequest.create([StrInternalRequest(**exampleRequestKwargs())], user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_optional_fields_are_not_sent_when_omitted(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequest.create([StrInternalRequest(**exampleRequestKwargs())], user=self.user)
        body = loads(sent.call_args.kwargs["data"])["requests"][0]
        self.assertNotIn("description", body)
        self.assertNotIn("tags", body)

    def test_amount_is_sent_as_it_arrives(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request"))
        kwargs = exampleRequestKwargs()
        kwargs["amount"] = 1500.5
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequest.create([StrInternalRequest(**kwargs)], user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"])["requests"][0]["amount"], 1500.5)

    def test_create_failures_are_not_input_errors(self):
        request = StrInternalRequest(**exampleRequestKwargs())
        with patch("starkcore.utils.rest.post", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strinternalrequest.create([request], user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.post", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.strinternalrequest.create([request], user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)


class TestStrInternalRequestRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-internal-request"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strinternalrequest.query(user=self.user, **filters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strinternalrequest.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)

    def test_get_parses_every_documented_attribute(self):
        body = fixture(slug, "GET /v2/str-internal-request/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            request = starkinfra.strinternalrequest.get("4786893418053632", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/4786893418053632")
        for key, value in body["request"].items():
            if key in ("created", "updated"):
                continue
            self.assertEqual(getattr(request, camel_to_snake(key)), value, key)
        self.assertEqual(request.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(request.updated, datetime(2022, 1, 1, 0, 0, 2))
        self.assertIsInstance(request.amount, int)

    def test_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/str-internal-request")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            requests, cursor = starkinfra.strinternalrequest.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([request.id for request in requests], ["4786893418053632"])

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strinternalrequest.get("4786893418053632", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strinternalrequest.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidPermission", "message": "Permission denied"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strinternalrequest.log.get("5718398139318272", user=self.user)
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


class TestStrInternalRequestLog(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_log_get_parses_the_snapshot_into_a_str_internal_request(self):
        body = fixture(slug, "GET /v2/str-internal-request/log/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strinternalrequest.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertIsInstance(log.request, StrInternalRequest)
        self.assertEqual(log.request.external_id, "my-internal-1")
        self.assertEqual(log.type, "success")
        self.assertEqual(log.errors, [])
        self.assertEqual(log.created, datetime(2022, 1, 1, 0, 0, 2))

    def test_failed_log_keeps_each_error_code_and_message(self):
        body = fixture(slug, "GET /v2/str-internal-request/log/:id")
        body["log"]["type"] = "failed"
        body["log"]["errors"] = [{"code": "invalidAccountNumber", "message": "Account number does not exist"}]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strinternalrequest.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertEqual(log.type, "failed")
        self.assertEqual(log.errors, [{"code": "invalidAccountNumber", "message": "Account number does not exist"}])
        self.assertEqual(log.errors[0]["code"], "invalidAccountNumber")
        self.assertEqual(log.errors[0]["message"], "Account number does not exist")

    def test_log_query_and_page_send_every_filter(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-internal-request/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            logs = list(starkinfra.strinternalrequest.log.query(user=self.user, **logFilters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelLogFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIsInstance(logs[0].request, StrInternalRequest)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strinternalrequest.log.page(cursor="abc", user=self.user, **logFilters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelLogFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIn("requestIds=1%2C2", sent.call_args.kwargs["url"])

    def test_internal_request_log_query_uses_request_ids(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-internal-request/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strinternalrequest.log.query(request_ids=["1"], user=self.user))
        query = parse_qs(urlsplit(sent.call_args.kwargs["url"]).query)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertEqual(query["requestIds"], ["1"])
        self.assertNotIn("reversalIds", query)

    def test_api_errors_raise_input_errors(self):
        body = {"errors": [{"code": "repeatedExternalId", "message": "External id already used"}]}
        with patch("starkcore.utils.rest.post", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strinternalrequest.create([StrInternalRequest(**exampleRequestKwargs())], user=self.user)
        self.assertEqual(context.exception.errors[0].code, "repeatedExternalId")


if __name__ == "__main__":
    main()
