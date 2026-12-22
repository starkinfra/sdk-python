import starkinfra
from json import loads
from datetime import datetime
from unittest import TestCase, main
from unittest.mock import patch
from requests import Timeout
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrInstitutionReversal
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


slug = "str-institution-reversal"
resourceUrl = sandboxBase + slug

requiredParameters = [
    "amount", "external_id", "end_to_end_id", "reason",
]

attributeParameters = [
    "description", "tags", "id", "status", "sender_bank_code", "receiver_bank_code", "bacen_id", "return_id",
    "flow", "bank_code", "created", "updated",
]

filterParameters = ["limit", "after", "before", "status", "ids", "end_to_end_ids", "external_ids", "tags"]

logFilterParameters = ["limit", "after", "before", "types", "reversal_ids"]

logFilters = {
    "limit": 5,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "types": ["success"],
    "reversal_ids": ["1", "2"],
}

camelLogFilters = {
    "limit": ["5"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "types": ["success"],
    "reversalIds": ["1,2"],
}


def exampleReversalKwargs():
    return {
        "amount": 1000000,
        "external_id": "my-institution-reversal-1",
        "end_to_end_id": "STR20220101000000011",
        "reason": "duplicatedAmount",
    }


class TestStrInstitutionReversalSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrInstitutionReversal), requiredParameters + attributeParameters)
        self.assertEqual(parameters(starkinfra.strinstitutionreversal.create), ["reversals", "user"])
        self.assertEqual(parameters(starkinfra.strinstitutionreversal.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strinstitutionreversal.query), filterParameters + ["user"])
        self.assertEqual(parameters(starkinfra.strinstitutionreversal.page), ["cursor"] + filterParameters + ["user"])

    def test_log_parameters_keep_the_documented_order(self):
        log = starkinfra.strinstitutionreversal.log
        self.assertEqual(
            parameters(starkinfra.strinstitutionreversal.Log),
            ["id", "reversal", "type", "errors", "created"],
        )
        self.assertEqual(parameters(log.get), ["id", "user"])
        self.assertEqual(parameters(log.query), logFilterParameters + ["user"])
        self.assertEqual(parameters(log.page), ["cursor"] + logFilterParameters + ["user"])


class TestStrInstitutionReversalCreate(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_create_sends_the_documented_body(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-institution-reversal"))
        reversal = StrInstitutionReversal(
            description="Duplicated transfer",
            tags=["reversals"],
            **exampleReversalKwargs()
        )
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            reversals = starkinfra.strinstitutionreversal.create([reversal], user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {"reversals": [{
            "amount": 1000000,
            "externalId": "my-institution-reversal-1",
            "endToEndId": "STR20220101000000011",
            "reason": "duplicatedAmount",
            "description": "Duplicated transfer",
            "tags": ["reversals"],
        }]})
        self.assertEqual(len(reversals), 1)
        self.assertIsInstance(reversals[0], StrInstitutionReversal)
        self.assertEqual(reversals[0].status, "created")

    def test_create_is_signed_and_targets_the_infra_sandbox(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-institution-reversal"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinstitutionreversal.create(
                [StrInstitutionReversal(**exampleReversalKwargs())],
                user=self.user,
            )
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_optional_fields_are_not_sent_when_omitted(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-institution-reversal"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinstitutionreversal.create(
                [StrInstitutionReversal(**exampleReversalKwargs())],
                user=self.user,
            )
        body = loads(sent.call_args.kwargs["data"])["reversals"][0]
        self.assertNotIn("description", body)
        self.assertNotIn("tags", body)

    def test_amount_is_sent_as_it_arrives(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-institution-reversal"))
        kwargs = exampleReversalKwargs()
        kwargs["amount"] = 1500.5
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinstitutionreversal.create([StrInstitutionReversal(**kwargs)], user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"])["reversals"][0]["amount"], 1500.5)

    def test_create_failures_are_not_input_errors(self):
        reversal = StrInstitutionReversal(**exampleReversalKwargs())
        with patch("starkcore.utils.rest.post", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strinstitutionreversal.create([reversal], user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.post", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.strinstitutionreversal.create([reversal], user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)


class TestStrInstitutionReversalRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-institution-reversal"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strinstitutionreversal.query(user=self.user, **filters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strinstitutionreversal.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)

    def test_get_parses_every_documented_attribute(self):
        body = fixture(slug, "GET /v2/str-institution-reversal/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            reversal = starkinfra.strinstitutionreversal.get("4876913460117504", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/4876913460117504")
        for key, value in body["reversal"].items():
            if key in ("created", "updated"):
                continue
            self.assertEqual(getattr(reversal, camel_to_snake(key)), value, key)
        self.assertEqual(reversal.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(reversal.updated, datetime(2022, 1, 1, 0, 0, 2))
        self.assertIsInstance(reversal.amount, int)

    def test_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/str-institution-reversal")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            reversals, cursor = starkinfra.strinstitutionreversal.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([reversal.id for reversal in reversals], ["4876913460117504"])

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strinstitutionreversal.get("4876913460117504", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strinstitutionreversal.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidPermission", "message": "Permission denied"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strinstitutionreversal.log.get("6052271184347136", user=self.user)
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


class TestStrInstitutionReversalLog(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_log_get_parses_the_snapshot_into_a_str_institution_reversal(self):
        body = fixture(slug, "GET /v2/str-institution-reversal/log/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strinstitutionreversal.log.get("6052271184347136", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/6052271184347136")
        self.assertIsInstance(log.reversal, StrInstitutionReversal)
        self.assertEqual(log.reversal.external_id, "my-institution-reversal-1")
        self.assertEqual(log.type, "success")
        self.assertEqual(log.errors, [])
        self.assertEqual(log.created, datetime(2022, 1, 1, 0, 0, 2))

    def test_failed_log_keeps_each_error_code_and_message(self):
        body = fixture(slug, "GET /v2/str-institution-reversal/log/:id")
        body["log"]["type"] = "failed"
        body["log"]["errors"] = [{"code": "invalidAccountNumber", "message": "Account number does not exist"}]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strinstitutionreversal.log.get("6052271184347136", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/6052271184347136")
        self.assertEqual(log.type, "failed")
        self.assertEqual(log.errors, [{"code": "invalidAccountNumber", "message": "Account number does not exist"}])
        self.assertEqual(log.errors[0]["code"], "invalidAccountNumber")
        self.assertEqual(log.errors[0]["message"], "Account number does not exist")

    def test_log_query_and_page_send_every_filter(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-institution-reversal/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            logs = list(starkinfra.strinstitutionreversal.log.query(user=self.user, **logFilters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelLogFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIsInstance(logs[0].reversal, StrInstitutionReversal)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strinstitutionreversal.log.page(cursor="abc", user=self.user, **logFilters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelLogFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertIn("reversalIds=1%2C2", sent.call_args.kwargs["url"])

    def test_api_errors_raise_input_errors(self):
        body = {"errors": [{"code": "repeatedExternalId", "message": "External id already used"}]}
        with patch("starkcore.utils.rest.post", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strinstitutionreversal.create(
                    [StrInstitutionReversal(**exampleReversalKwargs())],
                    user=self.user,
                )
        self.assertEqual(context.exception.errors[0].code, "repeatedExternalId")


if __name__ == "__main__":
    main()
