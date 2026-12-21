import starkinfra
from json import loads
from datetime import datetime
from unittest import TestCase, main
from unittest.mock import patch
from requests import Timeout
from urllib.parse import parse_qs, urlsplit
from starkcore.error import InputErrors, InternalServerError, UnknownError
from starkcore.utils.case import camel_to_snake
from starkinfra import StrInternalRequestScheduler
from tests.unit.transport import (
    endpoint,
    exampleUser,
    fakeResponse,
    fixture,
    parameters,
    sandboxBase,
)


slug = "str-internal-request-scheduler"
resourceUrl = sandboxBase + slug

optionalParameters = ["settlement_percentage", "settlement_amount", "electronic_percentage", "electronic_amount"]

attributeParameters = ["id", "bank_code", "status", "created", "updated"]

filterParameters = ["limit", "after", "before", "status"]

logFilterParameters = ["limit", "after", "before", "types", "scheduler_ids"]

filters = {
    "limit": 10,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "status": ["created", "active"],
}

camelFilters = {
    "limit": ["10"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "status": ["created,active"],
}

logFilters = {
    "limit": 5,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "types": ["active", "failed"],
    "scheduler_ids": ["1", "2"],
}

camelLogFilters = {
    "limit": ["5"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "types": ["active,failed"],
    "schedulerIds": ["1,2"],
}


def exampleSchedulerKwargs():
    return {"settlement_percentage": "80", "electronic_amount": 1000000}


class TestStrInternalRequestSchedulerSignature(TestCase):

    def test_parameters_keep_the_documented_order(self):
        self.assertEqual(parameters(StrInternalRequestScheduler), optionalParameters + attributeParameters)
        self.assertEqual(parameters(starkinfra.strinternalrequestscheduler.create), ["scheduler", "user"])
        self.assertEqual(parameters(starkinfra.strinternalrequestscheduler.get), ["id", "user"])
        self.assertEqual(parameters(starkinfra.strinternalrequestscheduler.query), filterParameters + ["user"])
        self.assertEqual(
            parameters(starkinfra.strinternalrequestscheduler.page),
            ["cursor"] + filterParameters + ["user"],
        )
        self.assertEqual(
            parameters(starkinfra.strinternalrequestscheduler.update),
            ["id"] + optionalParameters + ["user"],
        )

    def test_log_parameters_keep_the_documented_order(self):
        log = starkinfra.strinternalrequestscheduler.log
        self.assertEqual(
            parameters(starkinfra.strinternalrequestscheduler.Log),
            ["id", "scheduler", "type", "errors", "created"],
        )
        self.assertEqual(parameters(log.get), ["id", "user"])
        self.assertEqual(parameters(log.query), logFilterParameters + ["user"])
        self.assertEqual(parameters(log.page), ["cursor"] + logFilterParameters + ["user"])


class TestStrInternalRequestSchedulerCreate(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_create_sends_the_documented_body(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        scheduler = StrInternalRequestScheduler(
            settlement_amount=500,
            electronic_percentage="12.5",
        )
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.create(scheduler, user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementAmount": 500,
            "electronicPercentage": "12.5",
        })

    def test_create_scheduler_uses_the_single_envelope(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        scheduler = StrInternalRequestScheduler(**exampleSchedulerKwargs())
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            created = starkinfra.strinternalrequestscheduler.create(scheduler, user=self.user)
        # post_single sends the object itself, with no list and no wrapper, as the API reference's request shows
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementPercentage": "80",
            "electronicAmount": 1000000,
        })
        self.assertIsInstance(created, StrInternalRequestScheduler)
        self.assertEqual(created.id, "5629499534213120")
        self.assertEqual(created.status, "created")
        self.assertEqual(created.bank_code, "20018183")

    def test_create_is_signed_and_targets_the_infra_sandbox(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.create(
                StrInternalRequestScheduler(**exampleSchedulerKwargs()),
                user=self.user,
            )
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl)
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_optional_fields_are_not_sent_when_omitted(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.create(
                StrInternalRequestScheduler(electronic_amount=1000000),
                user=self.user,
            )
        body = loads(sent.call_args.kwargs["data"])
        self.assertEqual(body, {"electronicAmount": 1000000})
        for name in ("settlementPercentage", "settlementAmount", "electronicPercentage"):
            self.assertNotIn(name, body)

    def test_create_accepts_a_dictionary(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            created = starkinfra.strinternalrequestscheduler.create(
                {"settlement_percentage": "80", "electronic_amount": 1000000},
                user=self.user,
            )
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementPercentage": "80",
            "electronicAmount": 1000000,
        })
        self.assertIsInstance(created, StrInternalRequestScheduler)

    def test_values_and_rules_pass_through_unchecked(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        scheduler = StrInternalRequestScheduler(
            settlement_percentage="80",
            settlement_amount=500,
            electronic_percentage=12.5,
        )
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.create(scheduler, user=self.user)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementPercentage": "80",
            "settlementAmount": 500,
            "electronicPercentage": 12.5,
        })

    def test_create_failures_are_not_input_errors(self):
        scheduler = StrInternalRequestScheduler(**exampleSchedulerKwargs())
        with patch("starkcore.utils.rest.post", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strinternalrequestscheduler.create(scheduler, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.post", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.strinternalrequestscheduler.create(scheduler, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)

    def test_api_errors_raise_input_errors(self):
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidPermission", "message": "Permission not granted"}]}
        with patch("starkcore.utils.rest.post", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strinternalrequestscheduler.create(
                    StrInternalRequestScheduler(**exampleSchedulerKwargs()),
                    user=exampleUser(),
                )
        self.assertEqual(context.exception.errors[0].code, "invalidPermission")

    def test_create_sends_only_the_creation_fields_of_a_fetched_scheduler(self):
        body = fixture(slug, "GET /v2/str-internal-request-scheduler/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            fetched = starkinfra.strinternalrequestscheduler.get("5629499534213120", user=self.user)
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.create(fetched, user=self.user)
        sentBody = loads(sent.call_args.kwargs["data"])
        creationFields = {"settlementPercentage", "settlementAmount", "electronicPercentage", "electronicAmount"}
        self.assertTrue(set(sentBody) <= creationFields)
        for name in ("id", "bankCode", "status", "created", "updated"):
            self.assertNotIn(name, sentBody)
        self.assertEqual(sentBody, {
            "settlementPercentage": fetched.settlement_percentage,
            "settlementAmount": fetched.settlement_amount,
            "electronicPercentage": fetched.electronic_percentage,
            "electronicAmount": fetched.electronic_amount,
        })
        self.assertEqual(sentBody["settlementAmount"], 0)
        self.assertEqual(sentBody["electronicPercentage"], "")

    def test_create_converts_a_dict_scheduler(self):
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        with patch("starkcore.utils.rest.post", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.create(
                {"settlement_amount": 500, "electronic_percentage": "12.5"},
                user=self.user,
            )
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementAmount": 500,
            "electronicPercentage": "12.5",
        })

    def test_create_rejects_a_dict_with_an_unknown_field(self):
        with patch("starkcore.utils.rest.post") as sent:
            with self.assertRaises(TypeError):
                starkinfra.strinternalrequestscheduler.create(
                    {"settlement_amount": 500, "unknown_field": 1},
                    user=self.user,
                )
        sent.assert_not_called()

    def test_create_leaves_the_callers_scheduler_unchanged(self):
        body = fixture(slug, "GET /v2/str-internal-request-scheduler/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)):
            fetched = starkinfra.strinternalrequestscheduler.get("5629499534213120", user=self.user)
        response = fakeResponse(fixture(slug, "POST /v2/str-internal-request-scheduler"))
        with patch("starkcore.utils.rest.post", return_value=response):
            starkinfra.strinternalrequestscheduler.create(fetched, user=self.user)
        self.assertEqual(fetched.id, "5629499534213120")
        self.assertEqual(fetched.status, body["scheduler"]["status"])


class TestStrInternalRequestSchedulerRead(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_query_and_page_send_every_filter_in_camel_case(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-internal-request-scheduler"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strinternalrequestscheduler.query(user=self.user, **filters))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelFilters)
        self.assertIn("status=created%2Cactive", sent.call_args.kwargs["url"])
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.page(cursor="abc", user=self.user, **filters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelFilters, cursor=["abc"]))
        self.assertIn("status=created%2Cactive", sent.call_args.kwargs["url"])

    def test_get_parses_every_documented_attribute(self):
        body = fixture(slug, "GET /v2/str-internal-request-scheduler/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            scheduler = starkinfra.strinternalrequestscheduler.get("5629499534213120", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/5629499534213120")
        for key, value in body["scheduler"].items():
            if key in ("created", "updated"):
                continue
            self.assertEqual(getattr(scheduler, camel_to_snake(key)), value, key)
        self.assertEqual(scheduler.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(scheduler.updated, datetime(2022, 1, 1, 0, 0, 2))
        self.assertEqual(scheduler.settlement_percentage, "80")
        self.assertEqual(scheduler.settlement_amount, 0)
        self.assertEqual(scheduler.electronic_percentage, "")
        self.assertEqual(scheduler.electronic_amount, 1000000)

    def test_page_returns_the_cursor(self):
        body = fixture(slug, "GET /v2/str-internal-request-scheduler")
        body["cursor"] = "abc"
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            schedulers, cursor = starkinfra.strinternalrequestscheduler.page(user=self.user)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl)
        self.assertEqual(cursor, "abc")
        self.assertEqual([scheduler.id for scheduler in schedulers], ["5629499534213120"])

    def test_read_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.get", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strinternalrequestscheduler.get("5629499534213120", user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.get", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                list(starkinfra.strinternalrequestscheduler.query(user=self.user))
        self.assertNotIsInstance(context.exception, InputErrors)

    def test_get_refused_while_created_raises_input_errors(self):
        # the error code for this refusal is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidStatus", "message": "Scheduler is not active"}]}
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strinternalrequestscheduler.get("5629499534213120", user=self.user)
        self.assertEqual(context.exception.errors[0].code, "invalidStatus")


class TestStrInternalRequestSchedulerUpdate(TestCase):

    def setUp(self):
        self.user = exampleUser()
        self.schedulerId = "5629499534213120"

    def test_update_sends_only_the_informed_fields(self):
        response = fakeResponse(fixture(slug, "PATCH /v2/str-internal-request-scheduler/:id"))
        with patch("starkcore.utils.rest.patch", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.update(self.schedulerId, settlement_amount=100000, user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/" + self.schedulerId)
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {"settlementAmount": 100000})
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_update_maps_every_field(self):
        response = fakeResponse(fixture(slug, "PATCH /v2/str-internal-request-scheduler/:id"))
        with patch("starkcore.utils.rest.patch", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.update(
                self.schedulerId,
                settlement_percentage="80",
                settlement_amount=1,
                electronic_percentage="50",
                electronic_amount=2,
                user=self.user,
            )
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementPercentage": "80",
            "settlementAmount": 1,
            "electronicPercentage": "50",
            "electronicAmount": 2,
        })

    def test_update_without_fields_sends_an_empty_body(self):
        # the SDK sends the empty body as asked; how the API handles an update with no field is not confirmed yet
        response = fakeResponse(fixture(slug, "PATCH /v2/str-internal-request-scheduler/:id"))
        with patch("starkcore.utils.rest.patch", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.update(self.schedulerId, user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/" + self.schedulerId)
        self.assertEqual(sent.call_args.kwargs["data"], "")
        self.assertTrue({"Access-Id", "Access-Time", "Access-Signature"} <= set(sent.call_args.kwargs["headers"]))

    def test_update_sends_the_complete_configuration(self):
        response = fakeResponse(fixture(slug, "PATCH /v2/str-internal-request-scheduler/:id"))
        with patch("starkcore.utils.rest.patch", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.update(
                self.schedulerId,
                settlement_percentage="80",
                electronic_amount=1000000,
                user=self.user,
            )
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementPercentage": "80",
            "electronicAmount": 1000000,
        })

    def test_update_keeps_empty_and_zero_values_as_given(self):
        response = fakeResponse(fixture(slug, "PATCH /v2/str-internal-request-scheduler/:id"))
        with patch("starkcore.utils.rest.patch", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.update(
                self.schedulerId,
                settlement_percentage="",
                settlement_amount=0,
                user=self.user,
            )
        self.assertEqual(loads(sent.call_args.kwargs["data"]), {
            "settlementPercentage": "",
            "settlementAmount": 0,
        })

    def test_update_parses_the_returned_scheduler(self):
        body = fixture(slug, "PATCH /v2/str-internal-request-scheduler/:id")
        with patch("starkcore.utils.rest.patch", return_value=fakeResponse(body)):
            scheduler = starkinfra.strinternalrequestscheduler.update(
                self.schedulerId,
                settlement_percentage="50",
                electronic_amount=1000000,
                user=self.user,
            )
        self.assertIsInstance(scheduler, StrInternalRequestScheduler)
        for key, value in body["scheduler"].items():
            if key in ("created", "updated"):
                continue
            self.assertEqual(getattr(scheduler, camel_to_snake(key)), value, key)
        self.assertEqual(scheduler.created, datetime(2022, 1, 1, 0, 0, 0))
        self.assertEqual(scheduler.updated, datetime(2022, 1, 1, 0, 0, 2))

    def test_update_failures_are_not_input_errors(self):
        with patch("starkcore.utils.rest.patch", side_effect=Timeout()):
            with self.assertRaises(UnknownError) as context:
                starkinfra.strinternalrequestscheduler.update(self.schedulerId, settlement_amount=1, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)
        with patch("starkcore.utils.rest.patch", return_value=fakeResponse({}, status=500)):
            with self.assertRaises(InternalServerError) as context:
                starkinfra.strinternalrequestscheduler.update(self.schedulerId, settlement_amount=1, user=self.user)
        self.assertNotIsInstance(context.exception, InputErrors)

    def test_update_api_errors_raise_input_errors(self):
        # the API's error catalog is not published yet, so the test pins only the error shape
        body = {"errors": [{"code": "invalidStatus", "message": "Scheduler cannot be updated"}]}
        with patch("starkcore.utils.rest.patch", return_value=fakeResponse(body, status=400)):
            with self.assertRaises(InputErrors) as context:
                starkinfra.strinternalrequestscheduler.update(self.schedulerId, settlement_amount=1, user=self.user)
        self.assertEqual(context.exception.errors[0].code, "invalidStatus")


class TestStrInternalRequestSchedulerLog(TestCase):

    def setUp(self):
        self.user = exampleUser()

    def test_log_get_parses_the_snapshot_into_a_str_internal_request_scheduler(self):
        body = fixture(slug, "GET /v2/str-internal-request-scheduler/log/:id")
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strinternalrequestscheduler.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertIsInstance(log, starkinfra.strinternalrequestscheduler.Log)
        self.assertIsInstance(log.scheduler, StrInternalRequestScheduler)
        self.assertEqual(log.scheduler.id, "5629499534213120")
        self.assertEqual(log.scheduler.settlement_percentage, "80")
        self.assertEqual(log.scheduler.electronic_amount, 1000000)
        self.assertEqual(log.type, "active")
        self.assertEqual(log.errors, [])
        self.assertEqual(log.created, datetime(2022, 1, 1, 0, 0, 2))

    def test_failed_log_keeps_each_error_code_and_message(self):
        body = fixture(slug, "GET /v2/str-internal-request-scheduler/log/:id")
        body["log"]["type"] = "failed"
        body["log"]["errors"] = [{"code": "invalidAccountNumber", "message": "Account number does not exist"}]
        with patch("starkcore.utils.rest.get", return_value=fakeResponse(body)) as sent:
            log = starkinfra.strinternalrequestscheduler.log.get("5718398139318272", user=self.user)
        self.assertEqual(sent.call_args.kwargs["url"], resourceUrl + "/log/5718398139318272")
        self.assertEqual(log.type, "failed")
        self.assertEqual(log.errors, [{"code": "invalidAccountNumber", "message": "Account number does not exist"}])
        self.assertEqual(log.errors[0]["code"], "invalidAccountNumber")
        self.assertEqual(log.errors[0]["message"], "Account number does not exist")

    def test_log_query_and_page_send_every_filter(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-internal-request-scheduler/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            logs = list(starkinfra.strinternalrequestscheduler.log.query(user=self.user, **logFilters))
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), camelLogFilters)
        self.assertIsInstance(logs[0].scheduler, StrInternalRequestScheduler)
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            starkinfra.strinternalrequestscheduler.log.page(cursor="abc", user=self.user, **logFilters)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertEqual(parse_qs(urlsplit(sent.call_args.kwargs["url"]).query), dict(camelLogFilters, cursor=["abc"]))
        self.assertIn("schedulerIds=1%2C2", sent.call_args.kwargs["url"])
        self.assertIn("types=active%2Cfailed", sent.call_args.kwargs["url"])

    def test_scheduler_log_query_uses_scheduler_ids(self):
        response = fakeResponse(fixture(slug, "GET /v2/str-internal-request-scheduler/log"))
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            list(starkinfra.strinternalrequestscheduler.log.query(scheduler_ids=["1"], user=self.user))
        query = parse_qs(urlsplit(sent.call_args.kwargs["url"]).query)
        self.assertEqual(endpoint(sent.call_args.kwargs["url"]), resourceUrl + "/log")
        self.assertEqual(query, {"schedulerIds": ["1"]})


if __name__ == "__main__":
    main()
