import os
import starkinfra
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrInternalRequestScheduler(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        schedulers = list(starkinfra.strinternalrequestscheduler.query(limit=5))
        self.assertTrue(len(schedulers) <= 5)

    def test_page(self):
        schedulers, cursor = starkinfra.strinternalrequestscheduler.page(limit=2)
        self.assertTrue(len(schedulers) <= 2)

    def test_get(self):
        # the API reference says the GET is refused while the scheduler is created or an update is pending, and
        # the status filter may not be available yet, so the active scheduler is picked client-side
        schedulers = list(starkinfra.strinternalrequestscheduler.query(limit=5))
        active = next((scheduler for scheduler in schedulers if scheduler.status == "active"), None)
        if active is None:
            self.skipTest("no active scheduler in the sandbox")
        scheduler = starkinfra.strinternalrequestscheduler.get(active.id)
        self.assertEqual(active.id, scheduler.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX=1 and STR_SANDBOX_WRITES=1 to write to the STR sandbox")
    def test_update(self):
        schedulers = list(starkinfra.strinternalrequestscheduler.query(limit=5))
        active = next((scheduler for scheduler in schedulers if scheduler.status == "active"), None)
        if active is None:
            self.skipTest("no active scheduler in the sandbox")
        logs = list(starkinfra.strinternalrequestscheduler.log.query(scheduler_ids=[active.id], limit=1))
        if logs and logs[0].type == "updating":
            self.skipTest("an update is still pending for this scheduler")
        # re-sending the current configuration keeps it unchanged; it still queues an update to the BCB
        configuration = {}
        for side in ("settlement", "electronic"):
            percentage = getattr(active, side + "_percentage")
            amount = getattr(active, side + "_amount")
            if percentage:
                configuration[side + "_percentage"] = percentage
            elif amount:
                configuration[side + "_amount"] = amount
        if not configuration:
            self.skipTest("the active scheduler has no configured value to re-send")
        scheduler = starkinfra.strinternalrequestscheduler.update(active.id, **configuration)
        self.assertEqual(active.id, scheduler.id)
        self.assertEqual(active.settlement_percentage, scheduler.settlement_percentage)
        self.assertEqual(active.settlement_amount, scheduler.settlement_amount)
        self.assertEqual(active.electronic_percentage, scheduler.electronic_percentage)
        self.assertEqual(active.electronic_amount, scheduler.electronic_amount)


if __name__ == "__main__":
    main()
