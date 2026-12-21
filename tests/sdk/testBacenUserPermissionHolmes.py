import os
import starkinfra
from unittest import TestCase, main, skipUnless


readEnabled = os.environ.get("STR_SANDBOX") == "1"
writeEnabled = readEnabled and os.environ.get("STR_SANDBOX_WRITES") == "1"


@skipUnless(readEnabled, "set STR_SANDBOX=1 to call the STR sandbox")
class TestBacenUserPermissionHolmes(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query(self):
        holmes = list(starkinfra.bacenuserpermissionholmes.query(limit=5))
        self.assertTrue(len(holmes) <= 5)

    def test_page(self):
        holmes, cursor = starkinfra.bacenuserpermissionholmes.page(limit=2)
        self.assertTrue(len(holmes) <= 2)

    def test_get(self):
        holmes = list(starkinfra.bacenuserpermissionholmes.query(limit=1))
        if not holmes:
            self.skipTest("no permission query in the sandbox")
        sherlock = starkinfra.bacenuserpermissionholmes.get(holmes[0].id)
        self.assertEqual(holmes[0].id, sherlock.id)

    @skipUnless(writeEnabled, "set STR_SANDBOX_WRITES=1 to create entities in the STR sandbox")
    def test_create(self):
        # the only tax id the sandbox answers for this query
        holmes = starkinfra.bacenuserpermissionholmes.create([
            starkinfra.BacenUserPermissionHolmes(tax_id="999.999.998-08", tags=["permission-holmes-test"]),
        ])
        self.assertEqual(1, len(holmes))
        self.assertEqual("created", holmes[0].status)
        self.assertEqual("999.999.998-08", holmes[0].tax_id)


if __name__ == "__main__":
    main()
