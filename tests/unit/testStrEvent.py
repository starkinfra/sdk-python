import starkinfra
from json import dumps
from importlib import import_module
from unittest import TestCase, main
from unittest.mock import patch
from ellipticcurve import Ecdsa, PrivateKey
from starkcore.error import InvalidSignatureError
from starkcore.utils.api import from_api_json
from starkcore.utils.cache import cache
from starkinfra.event import __event as eventModule
from tests.unit.transport import exampleUser, fixture


# (subscription prefix, resource package, snapshot attribute of the Log, snapshot class), one per .in/.out family
pairedFamilies = (
    ("str-ted-request", "strtedrequest", "request", starkinfra.StrTedRequest),
    ("str-ted-reversal", "strtedreversal", "reversal", starkinfra.StrTedReversal),
    ("str-external-request", "strexternalrequest", "request", starkinfra.StrExternalRequest),
    ("str-institution-request", "strinstitutionrequest", "request", starkinfra.StrInstitutionRequest),
    ("str-institution-reversal", "strinstitutionreversal", "reversal", starkinfra.StrInstitutionReversal),
    ("str-internal-request", "strinternalrequest", "request", starkinfra.StrInternalRequest),
)

# subscription -> (resource package, snapshot attribute of the Log, snapshot class)
strSubscriptions = {
    "{}.{}".format(prefix, flow): (package, snapshotName, snapshotClass)
    for prefix, package, snapshotName, snapshotClass in pairedFamilies
    for flow in ("in", "out")
}
strSubscriptions.update({
    "str-judicial-request.out": ("strjudicialrequest", "request", starkinfra.StrJudicialRequest),
    "str-bacen-payment": ("strbacenpayment", "payment", starkinfra.StrBacenPayment),
    "str-bacen-payment-request": ("strbacenpaymentrequest", "request", starkinfra.StrBacenPaymentRequest),
    "str-internal-request-scheduler": (
        "strinternalrequestscheduler", "scheduler", starkinfra.StrInternalRequestScheduler,
    ),
    "bacen-user-permission-holmes": ("bacenuserpermissionholmes", "holmes", starkinfra.BacenUserPermissionHolmes),
})

preExistingPackages = {
    "pix-key": "pixkey",
    "pix-claim": "pixclaim",
    "pix-chargeback": "pixchargeback",
    "pix-dispute": "pixdispute",
    "pix-infraction": "pixinfraction",
    "pix-request.in": "pixrequest",
    "pix-request.out": "pixrequest",
    "pix-reversal.in": "pixreversal",
    "pix-reversal.out": "pixreversal",
    "pix-pull-subscription": "pixpullsubscription",
    "pix-pull-request": "pixpullrequest",
    "issuing-card": "issuingcard",
    "issuing-invoice": "issuinginvoice",
    "issuing-purchase": "issuingpurchase",
    "credit-note": "creditnote",
    "business-identity": "businessidentity",
}

deliveryFields = ["attempt", "delivered", "deliveredTo", "dependencyId", "nextAttemptTime"]
deliveryAttributes = ["attempt", "delivered", "delivered_to", "dependency_id", "next_attempt_time"]


def event(subscription):
    return fixture("events", subscription)["event"]


def parsed(subscription):
    return from_api_json(eventModule._resource, event(subscription))


class TestStrEventMapping(TestCase):

    def test_each_str_subscription_parses_into_its_log_class(self):
        for subscription, (package, snapshotName, snapshotClass) in strSubscriptions.items():
            with self.subTest(subscription=subscription):
                result = parsed(subscription)
                self.assertIs(type(result.log), getattr(starkinfra, package).Log)
                self.assertIsInstance(getattr(result.log, snapshotName), snapshotClass)
                self.assertEqual(result.subscription, subscription)

    def test_contained_names_do_not_borrow_the_shorter_log(self):
        scheduler = parsed("str-internal-request-scheduler")
        self.assertIs(type(scheduler.log), starkinfra.strinternalrequestscheduler.Log)
        self.assertIsNot(type(scheduler.log), starkinfra.strinternalrequest.Log)
        payment = parsed("str-bacen-payment-request")
        self.assertIs(type(payment.log), starkinfra.strbacenpaymentrequest.Log)
        self.assertIsNot(type(payment.log), starkinfra.strbacenpayment.Log)

    def test_in_and_out_parse_into_the_same_class(self):
        for prefix, *_ in pairedFamilies:
            with self.subTest(prefix=prefix):
                self.assertIs(type(parsed(prefix + ".in").log), type(parsed(prefix + ".out").log))

    def test_unmapped_str_subscriptions_keep_the_raw_log(self):
        for subscription in ("str-external-reversal.in", "str-external-reversal.out", "str-notification"):
            with self.subTest(subscription=subscription):
                self.assertIsInstance(parsed(subscription).log, dict)
        unknown = event("str-ted-request.out")
        unknown["subscription"] = "str-barcode-payment.in"
        self.assertIsInstance(from_api_json(eventModule._resource, unknown).log, dict)

    def test_unknown_subscription_with_a_mapped_name_inside_keeps_the_raw_log(self):
        names = ("str-ted-request.out.extra", "x-str-ted-request.out", "str-ted-request", "str-judicial-request.in")
        for subscription in names:
            with self.subTest(subscription=subscription):
                unknown = event("str-ted-request.out")
                unknown["subscription"] = subscription
                self.assertIsInstance(from_api_json(eventModule._resource, unknown).log, dict)

    def test_delivery_fields_are_ignored(self):
        body = event("str-ted-request.out")
        for name in deliveryFields:
            self.assertIn(name, body)
        result = from_api_json(eventModule._resource, body)
        for name in deliveryAttributes:
            self.assertFalse(hasattr(result, name), name)

    def test_existing_subscriptions_are_unchanged(self):
        for subscription, package in preExistingPackages.items():
            with self.subTest(subscription=subscription):
                expected = import_module("starkinfra.{}.log.__log".format(package))._resource
                self.assertIs(eventModule._resource_by_subscription[subscription], expected)

    def test_mapped_str_subscriptions_match_the_catalog(self):
        mapped = set(eventModule._resource_by_subscription)
        strKeys = {key for key in mapped if key.startswith(("str-", "bacen-"))}
        self.assertEqual(strKeys, set(strSubscriptions))
        self.assertEqual(len(strKeys), 17)
        self.assertEqual(mapped - strKeys, set(preExistingPackages))


class TestStrEventParse(TestCase):

    def setUp(self):
        cache.pop("stark-public-key", None)
        self.addCleanup(cache.pop, "stark-public-key", None)
        self.privateKey = PrivateKey()

    def sign(self, content, privateKey=None):
        return Ecdsa.sign(content, privateKey or self.privateKey).toBase64()

    def lookup(self, **kwargs):
        kwargs = kwargs or {"return_value": [self.privateKey.publicKey()]}
        return patch("starkcore.utils.parse._get_public_keys", **kwargs)

    def parse(self, content, signature):
        return starkinfra.event.parse(content=content, signature=signature, user=exampleUser())

    def test_parse_verifies_and_types_a_signed_str_event(self):
        body = fixture("events", "str-ted-request.out")
        content = dumps(body)
        with self.lookup():
            result = self.parse(content, self.sign(content))
        self.assertIsInstance(result, starkinfra.Event)
        self.assertIs(type(result.log), starkinfra.strtedrequest.Log)
        self.assertEqual(result.log.request.amount, body["event"]["log"]["request"]["amount"])

    def test_parse_keeps_a_dict_log_for_a_signed_str_notification(self):
        content = dumps(fixture("events", "str-notification"))
        with self.lookup():
            result = self.parse(content, self.sign(content))
        self.assertIsInstance(result, starkinfra.Event)
        self.assertIsInstance(result.log, dict)
        self.assertEqual(result.log["type"], "strOpen")

    def test_parse_rejects_a_tampered_str_event(self):
        content = dumps(fixture("events", "str-ted-request.out"))
        signature = self.sign(content)
        tampered = content.replace("150000", "150001", 1)
        self.assertNotEqual(tampered, content)
        with self.lookup(), self.assertRaises(InvalidSignatureError):
            self.parse(tampered, signature)

    def test_parse_rejects_a_signature_from_another_key(self):
        content = dumps(fixture("events", "str-ted-request.out"))
        with self.lookup(), self.assertRaises(InvalidSignatureError):
            self.parse(content, self.sign(content, PrivateKey()))

    def test_parse_rejects_a_malformed_or_missing_signature(self):
        content = dumps(fixture("events", "str-ted-request.out"))
        for signature in ("not-base64", ""):
            with self.subTest(signature=signature):
                with self.lookup(), self.assertRaises(InvalidSignatureError):
                    self.parse(content, signature)

    def test_parse_uses_the_cached_public_key(self):
        content = dumps(fixture("events", "str-ted-request.out"))
        cache["stark-public-key"] = self.privateKey.publicKey()
        with self.lookup(side_effect=AssertionError("lookup must not run")):
            result = self.parse(content, self.sign(content))
        self.assertIs(type(result.log), starkinfra.strtedrequest.Log)

    def test_parse_refreshes_a_stale_cached_key(self):
        content = dumps(fixture("events", "str-ted-request.out"))
        cache["stark-public-key"] = PrivateKey().publicKey()
        with self.lookup() as getPublicKeys:
            result = self.parse(content, self.sign(content))
        getPublicKeys.assert_called_once()
        self.assertIs(type(result.log), starkinfra.strtedrequest.Log)


if __name__ == "__main__":
    main()
