import starkinfra
from copy import deepcopy
from requests import Timeout
from unittest import TestCase, main
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrInstitution
from tests.unit.transport import (
    endpoint,
    exampleUser,
    fakeResponse,
    fixture,
    parameters,
    sandboxBase,
)


slug = "str-institution"
operation = "GET /v2/str-institution"
resourceUrl = sandboxBase + slug


class TestStrInstitutionSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrInstitution), ["code", "ispb", "name", "full_name"])
        self.assertEqual(
            parameters(starkinfra.strinstitution.query),
            ["limit", "codes", "ispbs", "search", "user"],
        )

    def test_institution_has_only_query(self):
        for name in ("page", "get", "create", "log"):
            self.assertFalse(hasattr(starkinfra.strinstitution, name), name)


class TestStrInstitutionRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_sends_the_whole_limit_in_one_request(self):
        response = fakeResponse(fixture(slug, operation))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strinstitution.query(limit=5000, user=self.user))
        self.assertEqual(sent.call_count, 1)
        url = sent.call_args.kwargs["url"]
        self.assertEqual(endpoint(url), resourceUrl)
        self.assertEqual(parse_qs(urlsplit(url).query), {"limit": ["5000"]})

    def test_query_returns_ten_thousand_institutions_from_one_request(self):
        body = fixture(slug, operation)
        item = body["institutions"][0]
        body["institutions"] = [dict(item, ispb=str(10000000 + index)) for index in range(10000)]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            institutions = list(starkinfra.strinstitution.query(limit=10000, user=self.user))
        self.assertEqual(sent.call_count, 1)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), {"limit": ["10000"]})
        self.assertEqual(len(institutions), 10000)
        self.assertEqual(institutions[-1].ispb, "10009999")

    def test_query_ignores_a_cursor_in_the_response(self):
        body = fixture(slug, operation)
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            institutions = list(starkinfra.strinstitution.query(limit=10, user=self.user))
        self.assertEqual(sent.call_count, 1)
        self.assertEqual(len(institutions), len(body["institutions"]))

    def test_query_sends_codes_ispbs_and_search(self):
        response = fakeResponse(fixture(slug, operation))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strinstitution.query(
                codes=["341", "237"],
                ispbs=["60701190", "60746948"],
                search="itau unibanco",
                user=self.user,
            ))
        self.assertEqual(sent.call_count, 1)
        url = sent.call_args.kwargs["url"]
        self.assertEqual(endpoint(url), resourceUrl)
        self.assertEqual(parse_qs(urlsplit(url).query), {
            "codes": ["341,237"],
            "ispbs": ["60701190,60746948"],
            "search": ["itau unibanco"],
        })
        self.assertIn("codes=341%2C237", url)

    def test_query_parses_every_documented_attribute(self):
        body = fixture(slug, operation)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            institutions = list(starkinfra.strinstitution.query(user=self.user))
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), {})
        self.assertEqual(len(institutions), len(body["institutions"]))
        for institution, item in zip(institutions, body["institutions"]):
            self.assertIsInstance(institution, StrInstitution)
            for key, value in item.items():
                self.assertEqual(getattr(institution, camel_to_snake(key)), value, key)

    def test_query_keeps_an_empty_code(self):
        body = fixture(slug, operation)
        withoutCode = deepcopy(body["institutions"][0])
        withoutCode["code"] = ""
        body["institutions"] = [withoutCode]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            institutions = list(starkinfra.strinstitution.query(user=self.user))
        self.assertEqual(institutions[0].code, "")

    def test_query_sends_nothing_until_iterated(self):
        response = fakeResponse(fixture(slug, operation))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            institutions = starkinfra.strinstitution.query(user=self.user)
            self.assertEqual(sent.call_count, 0)
            next(institutions)
        self.assertEqual(sent.call_count, 1)

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            institutions = starkinfra.strinstitution.query(user=self.user)
            with self.assertRaises(UnknownError) as context:
                list(institutions)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strinstitution.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidPermission", "message": "Permission denied"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                list(starkinfra.strinstitution.query(user=self.user))
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")


if __name__ == "__main__":
    main()
