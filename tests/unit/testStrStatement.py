import starkinfra
from gzip import compress
from json import loads
from zoneinfo import ZoneInfo
from datetime import date, datetime, timedelta, timezone
from requests import Timeout
from unittest import TestCase, main
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrStatement
from tests.unit.transport import (
    endpoint,
    exampleUser,
    fakeResponse,
    fixture,
    parameters,
    sandboxBase,
)


slug = "str-statement"
resourceUrl = sandboxBase + slug

attributeParameters = [
    "type", "after", "before", "id", "status", "initial_balance", "final_balance", "transaction_count",
    "chunk_count", "created", "updated",
]

filters = {"limit": 10}

dateMessage = "after and before must be date-times, not dates"


def _createdBody(**window):
    response = fakeResponse(fixture(slug, "POST /v2/str-statement"))
    with patch("starkcore.utils.rest.post", return_value=response) as sent:
        starkinfra.strstatement.create(
            StrStatement(type="electronic", **window),
            user=exampleUser(),
        )
    return loads(sent.call_args.kwargs["data"])


class TestStrStatementSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrStatement), attributeParameters)
        self.assertEqual(parameters(starkinfra.strstatement.create), ["statement", "user"])
        self.assertEqual(parameters(starkinfra.strstatement.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strstatement.query), ["limit", "user"])
        self.assertEqual(parameters(starkinfra.strstatement.page), ["cursor", "limit", "user"])
        self.assertEqual(parameters(starkinfra.strstatement.csv), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strstatement.chunk), ["id", "number", "user"])

    def test_statement_has_no_log(self):
        self.assertFalse(hasattr(starkinfra.strstatement, "log"))


class TestStrStatementCreate(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_create_sends_the_window_as_date_times(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-statement"))
        statement = StrStatement(type="electronic", after=datetime(2022, 1, 1), before="2022-01-01T23:59:59+00:00")
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            created = starkinfra.strstatement.create(statement, user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))
        # post_single sends the entity itself, with no envelope, as the API reference's request shows
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "type": "electronic",
            "after": "2022-01-01T00:00:00+00:00",
            "before": "2022-01-01T23:59:59+00:00",
        })
        self.assertIsInstance(created, StrStatement)
        self.assertEqual(created.status, "created")
        self.assertEqual(created.id, "9902000000000001")

    def test_create_converts_an_aware_window_to_utc(self):
        body = _createdBody(
            after=datetime(2022, 1, 1, 21, 0, tzinfo=ZoneInfo("America/Sao_Paulo")),
            before=datetime(2022, 1, 2, 0, 0, tzinfo=timezone(timedelta(hours=-3))),
        )
        self.assertEqual(body["after"], "2022-01-02T00:00:00+00:00")
        self.assertEqual(body["before"], "2022-01-02T03:00:00+00:00")

    def test_create_converts_a_dict_window_to_utc(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-statement"))
        statement = {
            "type": "settlement",
            "after": datetime(2022, 1, 1, 21, 0, tzinfo=ZoneInfo("America/Sao_Paulo")),
            "before": "2022-01-02T02:59:59+00:00",
        }
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            created = starkinfra.strstatement.create(statement, user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "type": "settlement",
            "after": "2022-01-02T00:00:00+00:00",
            "before": "2022-01-02T02:59:59+00:00",
        })
        self.assertIsInstance(created, StrStatement)

    def test_create_rejects_a_dict_with_a_date_window(self):
        statement = {"type": "settlement", "after": date(2022, 1, 1), "before": "2022-01-01T23:59:59+00:00"}
        with patch("starkcore.utils.rest.post") as sent:
            with self.assertRaises(ValueError) as context:
                starkinfra.strstatement.create(statement, user=self.user)
        self.assertEqual(str(context.exception), dateMessage)
        sent.assert_not_called()

    def test_create_converts_a_window_assigned_after_construction(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-statement"))
        statement = StrStatement(type="settlement", after=datetime(2022, 1, 1), before=datetime(2022, 1, 1, 23, 59, 59))
        statement.after = datetime(2022, 1, 1, 21, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
        statement.before = "2022-01-02T02:59:59+00:00"
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strstatement.create(statement, user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "type": "settlement",
            "after": "2022-01-02T00:00:00+00:00",
            "before": "2022-01-02T02:59:59+00:00",
        })

    def test_create_rejects_a_window_assigned_after_construction(self):
        cases = [
            ("after", date(2022, 1, 1), ValueError, dateMessage),
            ("before", "2022-01-01", ValueError, dateMessage),
            ("after", "2022-01-01T00:00:00-03:00", RuntimeError, "invalid datetime string 2022-01-01T00:00:00-03:00"),
        ]
        for field, value, error, message in cases:
            with self.subTest(field=field, value=value):
                statement = StrStatement(
                    type="settlement",
                    after=datetime(2022, 1, 1),
                    before=datetime(2022, 1, 1, 23, 59, 59),
                )
                setattr(statement, field, value)
                with patch("starkcore.utils.rest.post") as sent:
                    with self.assertRaises(error) as context:
                        starkinfra.strstatement.create(statement, user=self.user)
                self.assertEqual(str(context.exception), message)
                sent.assert_not_called()

    def test_create_sends_only_the_request_fields_of_a_fetched_statement(self):
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(fixture(slug, "GET /v2/str-statement/:id"))):
            fetched = starkinfra.strstatement.get("9902000000000001", user=self.user)
        fetched.before = datetime(2022, 1, 1, 23, 0, tzinfo=timezone(timedelta(hours=-3)))
        response = fakeResponse(fixture(slug, "POST /v2/str-statement"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strstatement.create(fetched, user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "type": "settlement",
            "after": "2022-01-01T00:00:00+00:00",
            "before": "2022-01-02T02:00:00+00:00",
        })

    def test_create_rejects_a_missing_window(self):
        body = fixture(slug, "GET /v2/str-statement/:id")
        body["statement"]["after"] = body["statement"]["before"] = None
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            fetched = starkinfra.strstatement.get("9902000000000001", user=self.user)
        assigned = StrStatement(type="settlement", after=datetime(2022, 1, 1), before=datetime(2022, 1, 1, 23, 59, 59))
        assigned.before = None
        built = StrStatement(type="settlement", after=None, before=None)
        for statement in (fetched, assigned, built, {"type": "settlement", "after": None, "before": None}):
            with self.subTest(statement=statement):
                with patch("starkcore.utils.rest.post") as sent:
                    with self.assertRaises(ValueError) as context:
                        starkinfra.strstatement.create(statement, user=self.user)
                self.assertEqual(str(context.exception), "after and before are required")
                sent.assert_not_called()

    def test_create_leaves_the_callers_statement_unchanged(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-statement"))
        after = datetime(2022, 1, 1, 21, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
        statement = StrStatement(type="settlement", after=datetime(2022, 1, 1), before=datetime(2022, 1, 1, 23, 59, 59))
        statement.after = after
        with patch("starkcore.utils.rest.post", return_value=response):
            starkinfra.strstatement.create(statement, user=self.user)
        self.assertIs(statement.after, after)

    def test_create_keeps_the_time_of_a_datetime_subclass(self):
        class Moment(datetime):
            pass

        body = _createdBody(after=Moment(2022, 1, 1, 10, 30, 5), before=Moment(2022, 1, 1, 23, 59, 59))
        self.assertEqual(body["after"], "2022-01-01T10:30:05+00:00")
        self.assertEqual(body["before"], "2022-01-01T23:59:59+00:00")

    def test_create_rejects_a_date_only_window(self):
        for value in (date(2022, 1, 1), "2022-01-01"):
            with patch("starkcore.utils.rest.post") as sent:
                with self.assertRaises(ValueError) as context:
                    StrStatement(type="electronic", after=value, before="2022-01-01T23:59:59+00:00")
            self.assertEqual(str(context.exception), dateMessage)
            sent.assert_not_called()
        with patch("starkcore.utils.rest.post") as sent:
            with self.assertRaises(ValueError) as context:
                StrStatement(type="electronic", after="2022-01-01T00:00:00+00:00", before=date(2022, 1, 1))
        self.assertEqual(str(context.exception), dateMessage)
        sent.assert_not_called()

    def test_create_rejects_a_window_string_with_another_offset(self):
        with patch("starkcore.utils.rest.post") as sent:
            with self.assertRaises(RuntimeError):
                StrStatement(type="electronic", after="2022-01-01T00:00:00-03:00", before="2022-01-01T23:59:59+00:00")
        sent.assert_not_called()

    def test_create_rejects_a_window_that_is_not_a_date_time(self):
        for value in (1640995200, "not a date", b"2022-01-01T00:00:00+00:00"):
            with self.assertRaises(RuntimeError):
                StrStatement(type="electronic", after=value, before="2022-01-01T23:59:59+00:00")

    def test_create_parses_fractional_second_strings(self):
        body = _createdBody(after="2022-01-01T00:00:00.000000+00:00", before="2022-01-01T23:59:59.000000+00:00")
        self.assertEqual(body["after"], "2022-01-01T00:00:00+00:00")
        self.assertEqual(body["before"], "2022-01-01T23:59:59+00:00")

    def test_create_failures_are_not_input_errors(self):
        statement = StrStatement(type="electronic", after=datetime(2022, 1, 1), before=datetime(2022, 1, 1, 23, 59, 59))
        with patch("starkcore.utils.rest.post", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strstatement.create(statement, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.post", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.strstatement.create(statement, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)

    def test_api_errors_raise_input_errors(self):
        # statementRangeNotSameDay is not in a published error catalog yet: this pins only the error shape
        body = {"errors": [{"code": "statementRangeNotSameDay", "message": "after and before must be on the same day"}]}
        statement = StrStatement(type="electronic", after=datetime(2022, 1, 1), before=datetime(2022, 1, 2))
        with patch("starkcore.utils.rest.post", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strstatement.create(statement, user=self.user)
        self.assertEqual(context.exception.errors[0].code, "statementRangeNotSameDay")


class TestStrStatementRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-statement"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strstatement.query(user=self.user, **filters))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), {"limit": ["10"]})
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strstatement.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(
            parse_qs(urlsplit(sent.call_args.kwargs["url"]).query),
            {"limit": ["10"], "cursor": ["abc"]},
        )

    def test_get_parses_balances_and_counts_as_int(self):
        body = fixture(slug, "GET /v2/str-statement/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            statement = starkinfra.strstatement.get("9902000000000001", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/9902000000000001")
        for key, value in body["statement"].items():
            if key in ("after", "before", "created", "updated"):
                continue
            self.assertEqual(getattr(statement, camel_to_snake(key)), value, key)
        self.assertEqual(statement.after, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(statement.before, datetime(2022, 1, 1, 23, 59, 59))
        self.assertEqual(statement.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(statement.updated, datetime(2022, 1, 1, 0, 0, 2))
        for name in ("initial_balance", "final_balance", "transaction_count", "chunk_count"):
            self.assertIsInstance(getattr(statement, name), int, name)

    def test_get_keeps_the_balances_empty_until_the_statement_is_filled(self):
        body = fixture(slug, "POST /v2/str-statement")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            statement = starkinfra.strstatement.get("9902000000000001", user=self.user)
        self.assertIsNone(statement.initial_balance)
        self.assertIsNone(statement.final_balance)
        self.assertEqual(statement.status, "created")

    def test_get_keeps_a_null_window_as_none(self):
        body = fixture(slug, "GET /v2/str-statement/:id")
        body["statement"]["after"] = body["statement"]["before"] = None
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            statement = starkinfra.strstatement.get("9902000000000001", user=self.user)
        self.assertIsNone(statement.after)
        self.assertIsNone(statement.before)

    def test_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/str-statement")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            statements, cursor = starkinfra.strstatement.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([statement.id for statement in statements], ["9902000000000001"])

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strstatement.get("9902000000000001", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strstatement.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)


class TestStrStatementDownload(TestCase):

    def setUp(self):
        self.user = exampleUser()
        self.body = compress(b"id,amount\n1,100\n2,250\n")

    def test_csv_hits_the_documented_path_and_returns_the_bytes_unchanged(self):
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(self.body)) as sent:
            content = starkinfra.strstatement.csv("9902000000000001", user=self.user)
        self.assertEqual(content, self.body)
        self.assertEqual(content[:2], b"\x1f\x8b")
        self.assertEqual(sent.call_args.kwargs["url"], sandboxBase + "str-statement/9902000000000001/csv")
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_csv_returns_already_decoded_bytes_unchanged(self):
        # the API reference does not say how the gzip is delivered, so the SDK returns what arrives
        decoded = b"id,amount\n1,100\n2,250\n"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(decoded)):
            content = starkinfra.strstatement.csv("9902000000000001", user=self.user)
        self.assertEqual(content, decoded)

    def test_chunk_hits_the_numbered_path(self):
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(self.body)) as sent:
            content = starkinfra.strstatement.chunk("9902000000000001", 2, user=self.user)
        self.assertEqual(content, self.body)
        self.assertEqual(sent.call_args.kwargs["url"], sandboxBase + "str-statement/9902000000000001/chunk/2")
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_download_failures_are_not_input_errors(self):
        downloads = (
            ("csv", lambda: starkinfra.strstatement.csv("9902000000000001", user=self.user)),
            ("chunk", lambda: starkinfra.strstatement.chunk("9902000000000001", 1, user=self.user)),
        )
        for name, download in downloads:
            with self.subTest(download=name):
                with patch("starkcore.utils.rest.get", side_effect=Timeout()):
                    with self.assertRaises(UnknownError) as context:
                        download()
                self.assertNotIsInstance(context.exception, InputErrors)
                with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
                    with self.assertRaises(InternalServerError) as context:
                        download()
                self.assertNotIsInstance(context.exception, InputErrors)
                with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=404)):
                    with self.assertRaises(UnknownError) as context:
                        download()
                self.assertNotIsInstance(context.exception, InputErrors)

    def test_download_api_errors_raise_input_errors(self):
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidStatus", "message": "the statement has not reached status success"}]}
        downloads = (
            ("csv", lambda: starkinfra.strstatement.csv("9902000000000001", user=self.user)),
            ("chunk", lambda: starkinfra.strstatement.chunk("9902000000000001", 1, user=self.user)),
        )
        for name, download in downloads:
            with self.subTest(download=name):
                with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
                    with self.assertRaises(InputErrors) as context:
                        download()
                self.assertEqual(context.exception.errors[0].code, "invalidStatus")


if __name__ == "__main__":
    main()
