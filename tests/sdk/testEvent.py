import starkinfra
from random import choice
from json import loads, dumps
from unittest import TestCase, main
from tests.utils.user import exampleProject
from starkcore.error import InvalidSignatureError

starkinfra.user = exampleProject


class TestEventQuery(TestCase):

    def test_success(self):
        events = list(starkinfra.event.query(limit=5))
        for event in events:
            print(event.id)
            for attempt in starkinfra.event.attempt.query(event_ids=[event.id], limit=1):
                print(starkinfra.event.attempt.get(attempt.id).id)
                break


class TestEventPage(TestCase):

    def test_success(self):
        cursor = None
        ids = []
        for _ in range(2):
            events, cursor = starkinfra.event.page(limit=2, cursor=cursor)
            for event in events:
                print(event)
                self.assertFalse(event.id in ids)
                ids.append(event.id)
            if cursor is None:
                break
        self.assertTrue(len(ids) == 4)


class TestEventInfoGet(TestCase):
    def test_success(self):
        events = starkinfra.event.query(user=exampleProject)
        event_id = next(events).id
        event = starkinfra.event.get(user=exampleProject, id=event_id)
        self.assertIsNotNone(event.id)
        self.assertEqual(event_id, event.id)


class TestEventProcess(TestCase):
    content = '{"event": {"attempt": 0, "created": "2026-12-18T19:57:40.294792+00:00", "delivered": null, "deliveredTo": [], "dependencyId": null, "id": "5228530168758272", "log": {"created": "2026-12-18T19:57:38.282416+00:00", "errors": [], "id": "6633057161314304", "request": {"amount": 10000, "cashAmount": 100, "cashierBankCode": "32160637", "cashierType": "merchant", "created": "2026-12-18T19:57:38.247288+00:00", "description": "A Lannister always pays his debts", "disputeId": "", "endToEndId": "E321606372025121822467iUGqgo0011", "externalId": "", "fee": 0, "flow": "in", "id": "4963650352709632", "initiatorTaxId": "", "method": "manual", "priority": "high", "reason": null, "receiverAccountNumber": "00000", "receiverAccountType": "checking", "receiverBankCode": "32160637", "receiverBranchCode": "0001", "receiverKeyId": "", "receiverName": "Arya Stark", "receiverTaxId": "012.345.678-90", "reconciliationId": "", "requested": "", "senderAccountNumber": "00000", "senderAccountType": "checking", "senderBankCode": "32160637", "senderBranchCode": "0000", "senderName": "jamie Lannister", "senderTaxId": "114.126.049-23", "status": "processing", "tags": [], "updated": "2026-12-18T19:57:38.282444+00:00"}, "type": "processing"}, "nextAttemptTime": "2026-12-18T19:57:40.294792+00:00", "subscription": "pix-request.in", "workspaceId": "4828094443552768"}}'
    valid_signature = "MEQCIDtq/CWQ2krbcfXEGtUBxRFXYav7BrfirVKh7QXTQaHkAiByxS/LmHyLFHBDsmbFz+v6qbIZYgSAcCkrU4I/WYZ36g=="
    invalid_signature = "MEYCIQD0oFxFQX0fI6B7oqjwLhkRhkDjrOiD86wjjEKWdzkJbgIhAPNGUUdlNpYBe+npOaHa9WJopzy3WJYl8XJG6f4ek2R/"
    malformed_signature = "something is definitely wrong"

    def test_success(self):
        event = starkinfra.event.parse(
            content=self.content,
            signature=self.valid_signature
        )
        print(event)

    def test_normalized_success(self):
        event = starkinfra.event.parse(
            content=dumps(loads(self.content), sort_keys=False, indent=4),
            signature=self.valid_signature
        )
        print(event)

    def test_invalid_signature(self):
        with self.assertRaises(InvalidSignatureError):
            starkinfra.event.parse(
                content=self.content,
                signature=self.invalid_signature,
            )

    def test_malformed_signature(self):
        with self.assertRaises(InvalidSignatureError):
            starkinfra.event.parse(
                content=self.content,
                signature=self.malformed_signature,
            )


class TestEventDelete(TestCase):

    def test_success(self):
        event = choice(list(starkinfra.event.query(limit=100, is_delivered=True)))
        event = starkinfra.event.delete(event.id)
        print(event)


class TestEventSetDelivered(TestCase):

    def test_success(self):
        event = choice(list(starkinfra.event.query(limit=100, is_delivered=False)))
        assert event.is_delivered is False
        event = starkinfra.event.update(id=event.id, is_delivered=True)
        event = starkinfra.event.get(event.id)
        assert event.is_delivered is True
        print(event)


if __name__ == '__main__':
    main()
