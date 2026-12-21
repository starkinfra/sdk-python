import starkinfra
from json import loads
from datetime import datetime
from unittest import TestCase, main
from unittest.mock import patch
from requests import Timeout
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import BacenUserPermissionHolmes
from tests.unit.transport import (
    endpoint,
    exampleUser,
    fakeResponse,
    fixture,
    parameters,
    sandboxBase,
)


slug = "bacen-user-permission-holmes"
resourceUrl = sandboxBase + slug

requiredParameters = ["tax_id"]

optionalParameters = ["tags"]

attributeParameters = ["id", "bank_code", "status", "result", "permissions", "created", "updated"]

filterParameters = ["limit", "after", "before", "status", "ids", "tags"]

logFilterParameters = ["limit", "after", "before", "types", "holmes_ids"]

filters = {
    "limit": 10,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "status": ["solving", "solved"],
    "ids": ["1", "2"],
    "tags": ["a", "b"],
}

camelFilters = {
    "limit": ["10"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "status": ["solving,solved"],
    "ids": ["1,2"],
    "tags": ["a,b"],
}

logFilters = {
    "limit": 5,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "types": ["solved", "failed"],
    "holmes_ids": ["1", "2"],
}

camelLogFilters = {
    "limit": ["5"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "types": ["solved,failed"],
    "holmesIds": ["1,2"],
}

permissions = [
    {"result": "allowed", "type": "account"},
    {"result": "notAllowed", "type": "representative"},
]


class TestBacenUserPermissionHolmesSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(
            parameters(BacenUserPermissionHolmes),
            requiredParameters + optionalParameters + attributeParameters,
        )
        self.assertEqual(parameters(starkinfra.bacenuserpermissionholmes.create), ["holmes", "user"])
        self.assertEqual(parameters(starkinfra.bacenuserpermissionholmes.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.bacenuserpermissionholmes.query), filterParameters + ["user"])
        self.assertEqual(
            parameters(starkinfra.bacenuserpermissionholmes.page),
            ["cursor"] + filterParameters + ["user"],
        )

    def test_log_parameters_keep_the_documented_order(self):
        log = starkinfra.bacenuserpermissionholmes.log
        self.assertEqual(
            parameters(starkinfra.bacenuserpermissionholmes.Log),
            ["id", "holmes", "type", "errors", "created"],
        )
        self.assertEqual(parameters(log.get), ["id", "user"])
        self.assertEqual(parameters(log.query), logFilterParameters + ["user"])
        self.assertEqual(parameters(log.page), ["cursor"] + logFilterParameters + ["user"])


class TestBacenUserPermissionHolmesCreate(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_create_sends_the_documented_body(self):
        response = fakeResponse(fixture(slug, "POST /v2/bacen-user-permission-holmes"))
        holmes = [
            BacenUserPermissionHolmes(tax_id="999.999.998-08", tags=["employees"]),
            BacenUserPermissionHolmes(tax_id="012.345.678-90"),
        ]
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            created = starkinfra.bacenuserpermissionholmes.create(holmes, user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {"holmes": [
            {"taxId": "999.999.998-08", "tags": ["employees"]},
            {"taxId": "012.345.678-90"},
        ]})
        self.assertEqual(len(created), 1)
        self.assertIsInstance(created[0], BacenUserPermissionHolmes)
        self.assertEqual(created[0].id, "5203062548709376")
        self.assertEqual(created[0].status, "created")
        self.assertEqual(created[0].result, "")
        self.assertEqual(created[0].permissions, [])

    def test_holmes_create_uses_the_holmes_envelope(self):
        response = fakeResponse(fixture(slug, "POST /v2/bacen-user-permission-holmes"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.bacenuserpermissionholmes.create(
                [BacenUserPermissionHolmes(tax_id="999.999.998-08")],
                user=self.user,
            )
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {"holmes": [{"taxId": "999.999.998-08"}]})

    def test_create_is_signed_and_targets_the_infra_sandbox(self):
        response = fakeResponse(fixture(slug, "POST /v2/bacen-user-permission-holmes"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.bacenuserpermissionholmes.create(
                [BacenUserPermissionHolmes(tax_id="999.999.998-08")],
                user=self.user,
            )
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_optional_fields_are_not_sent_when_omitted(self):
        response = fakeResponse(fixture(slug, "POST /v2/bacen-user-permission-holmes"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.bacenuserpermissionholmes.create(
                [BacenUserPermissionHolmes(tax_id="999.999.998-08")],
                user=self.user,
            )
        self.assertNotIn("tags", loads(sent.call_args.kwargs["data"])["holmes"][0])

    def test_create_accepts_dictionaries(self):
        response = fakeResponse(fixture(slug, "POST /v2/bacen-user-permission-holmes"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            created = starkinfra.bacenuserpermissionholmes.create([{"tax_id": "999.999.998-08"}], user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {"holmes": [{"taxId": "999.999.998-08"}]})
        self.assertIsInstance(created[0], BacenUserPermissionHolmes)

    def test_create_failures_are_not_input_errors(self):
        holmes = [BacenUserPermissionHolmes(tax_id="999.999.998-08")]
        with patch("starkcore.utils.rest.post", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.bacenuserpermissionholmes.create(holmes, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.post", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.bacenuserpermissionholmes.create(holmes, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)

    def test_api_errors_raise_input_errors(self):
        body = {"errors": [{"code": "invalidPermission", "message": "Permission not granted"}]}
        with patch("starkcore.utils.rest.post", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.bacenuserpermissionholmes.create(
                    [BacenUserPermissionHolmes(tax_id="999.999.998-08")],
                    user=self.user,
                )
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


class TestBacenUserPermissionHolmesRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/bacen-user-permission-holmes"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.bacenuserpermissionholmes.query(user=self.user, **filters))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelFilters)
        self.assertIn("ids=1%2C2", sent.call_args.kwargs["url"])
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.bacenuserpermissionholmes.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelFilters, cursor=["abc"]))
        self.assertIn("tags=a%2Cb", sent.call_args.kwargs["url"])

    def test_get_parses_every_documented_attribute(self):
        body = fixture(slug, "GET /v2/bacen-user-permission-holmes/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            holmes = starkinfra.bacenuserpermissionholmes.get("5203062548709376", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/5203062548709376")
        for key, value in body["holmes"].items():
            if key in ("created", "updated"):
                continue
            self.assertEqual(getattr(holmes, camel_to_snake(key)), value, key)
        self.assertEqual(holmes.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(holmes.updated, datetime(2022, 1, 1, 0, 0, 2))
        self.assertEqual(holmes.tax_id, "012.345.678-90")
        self.assertEqual(holmes.status, "solved")
        self.assertEqual(holmes.result, "found")

    def test_holmes_keeps_permissions_as_returned(self):
        body = fixture(slug, "GET /v2/bacen-user-permission-holmes/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            holmes = starkinfra.bacenuserpermissionholmes.get("5203062548709376", user=self.user)
        self.assertEqual(holmes.permissions, permissions)
        # permissions may also arrive as plain strings; whatever arrives is kept as it is
        body["holmes"]["permissions"] = ["account", "representative"]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            holmes = starkinfra.bacenuserpermissionholmes.get("5203062548709376", user=self.user)
        self.assertEqual(holmes.permissions, ["account", "representative"])

    def test_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/bacen-user-permission-holmes")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            holmes, cursor = starkinfra.bacenuserpermissionholmes.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([item.id for item in holmes], ["5203062548709376"])
        self.assertEqual(holmes[0].permissions, permissions)

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.bacenuserpermissionholmes.get("5203062548709376", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.bacenuserpermissionholmes.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)


class TestBacenUserPermissionHolmesLog(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_holmes_log_parses_the_snapshot_into_holmes(self):
        body = fixture(slug, "GET /v2/bacen-user-permission-holmes/log/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.bacenuserpermissionholmes.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertIsInstance(log, starkinfra.bacenuserpermissionholmes.Log)
        self.assertIsInstance(log.holmes, BacenUserPermissionHolmes)
        self.assertEqual(log.holmes.tax_id, "012.345.678-90")
        self.assertEqual(log.holmes.permissions, permissions)
        self.assertEqual(log.type, "solved")
        self.assertEqual(log.errors, [])
        self.assertEqual(log.created, datetime(2022, 1, 1, 0, 0, 2))

    def test_failed_log_keeps_each_error_code_and_message(self):
        body = fixture(slug, "GET /v2/bacen-user-permission-holmes/log/:id")
        body["log"]["type"] = "failed"
        body["log"]["errors"] = [{"code": "invalidAccountNumber", "message": "Account number does not exist"}]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.bacenuserpermissionholmes.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertEqual(log.type, "failed")
        self.assertEqual(log.errors, [{"code": "invalidAccountNumber", "message": "Account number does not exist"}])
        self.assertEqual(log.errors[0]["code"], "invalidAccountNumber")
        self.assertEqual(log.errors[0]["message"], "Account number does not exist")

    def test_log_query_and_page_send_every_filter(self):
        response = fakeResponse(fixture(slug, "GET /v2/bacen-user-permission-holmes/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            logs = list(starkinfra.bacenuserpermissionholmes.log.query(user=self.user, **logFilters))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelLogFilters)
        self.assertIsInstance(logs[0].holmes, BacenUserPermissionHolmes)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.bacenuserpermissionholmes.log.page(cursor="abc", user=self.user, **logFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelLogFilters, cursor=["abc"]))
        self.assertIn("holmesIds=1%2C2", sent.call_args.kwargs["url"])
        self.assertIn("types=solved%2Cfailed", sent.call_args.kwargs["url"])


if __name__ == "__main__":
    main()
