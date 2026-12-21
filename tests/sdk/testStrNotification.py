import os
import starkinfra
from unittest import TestCase, main, skipUnless


@skipUnless(os.environ.get("STR_SANDBOX") == "1", "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrNotification(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        notifications = list(starkinfra.strnotification.query(limit=5))
        self.assertTrue(len(notifications) <= 5)

    def test_page(self):
        notifications, cursor = starkinfra.strnotification.page(limit=2)
        self.assertTrue(len(notifications) <= 2)

    def test_get(self):
        notifications = list(starkinfra.strnotification.query(limit=1))
        if not notifications:
            self.skipTest("no notification in the sandbox")
        notification = starkinfra.strnotification.get(notifications[0].id)
        self.assertEqual(notifications[0].id, notification.id)


if __name__ == "__main__":
    main()
