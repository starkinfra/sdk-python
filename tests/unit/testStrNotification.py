import starkinfra
from datetime import date, datetime
from requests import Timeout
from unittest import TestCase, main
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrNotification
from tests.unit.transport import (
    endpoint,
    exampleUser,
    fakeResponse,
    fixture,
    parameters,
    sandboxBase,
)


slug = "str-notification"
resourceUrl = sandboxBase + slug

attributeParameters = [
    "id", "bank_code", "type", "description", "metadata", "reference_date", "created", "updated",
]

filterParameters = ["limit", "after", "before", "ids", "reference_date", "types"]

filters = {
    "limit": 10,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "ids": ["1", "2"],
    "reference_date": "2022-01-01",
    "types": ["strOpen", "strClose"],
}

camelFilters = {
    "limit": ["10"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "ids": ["1,2"],
    "referenceDate": ["2022-01-01"],
    "types": ["strOpen,strClose"],
}


class TestStrNotificationSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrNotification), attributeParameters)
        self.assertEqual(parameters(starkinfra.strnotification.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strnotification.query), filterParameters + ["user"])
        self.assertEqual(parameters(starkinfra.strnotification.page), ["cursor"] + filterParameters + ["user"])

    def test_notification_has_no_create_and_no_log(self):
        self.assertFalse(hasattr(starkinfra.strnotification, "create"))
        self.assertFalse(hasattr(starkinfra.strnotification, "log"))


class TestStrNotificationRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_notification_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-notification"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strnotification.query(user=self.user, **filters))
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strnotification.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelFilters, cursor=["abc"]))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertIn("ids=1%2C2", sent.call_args.kwargs["url"])
        self.assertIn("types=strOpen%2CstrClose", sent.call_args.kwargs["url"])

    def test_notification_filters_accept_dates(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-notification"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strnotification.query(
                after=date(2022, 1, 1),
                before=date(2022, 1, 2),
                reference_date=date(2022, 1, 1),
                user=self.user,
            ))
        query = parse_qs(urlsplit(sent.call_args.kwargs["url"]).query)
        self.assertEqual(query, {"after": ["2022-01-01"], "before": ["2022-01-02"], "referenceDate": ["2022-01-01"]})
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)

    def test_notification_parses_reference_date_as_date(self):
        body = fixture(slug, "GET /v2/str-notification/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            notification = starkinfra.strnotification.get("4644337115725824", user=self.user)
        self.assertIsInstance(notification.reference_date, date)
        self.assertNotIsInstance(notification.reference_date, datetime)
        self.assertEqual(notification.reference_date, date(2022, 1, 1))

    def test_notification_get_parses_every_documented_attribute(self):
        body = fixture(slug, "GET /v2/str-notification/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            notification = starkinfra.strnotification.get("4644337115725824", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/4644337115725824")
        self.assertIsInstance(notification, StrNotification)
        for key, value in body["notification"].items():
            if key in ("referenceDate", "created", "updated"):
                continue
            self.assertEqual(getattr(notification, camel_to_snake(key)), value, key)
        self.assertEqual(notification.metadata, {})
        self.assertEqual(notification.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(notification.updated, datetime(2022, 1, 1, 0, 0, 0))

    def test_notification_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/str-notification")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            notifications, cursor = starkinfra.strnotification.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([notification.id for notification in notifications], ["4644337115725824"])

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strnotification.get("4644337115725824", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.strnotification.get("4644337115725824", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        body = {"errors": [{"code": "invalidPermission", "message": "Permission denied"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strnotification.get("4644337115725824", user=self.user)
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


if __name__ == "__main__":
    main()
