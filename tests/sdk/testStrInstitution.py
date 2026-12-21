import os
import starkinfra
from unittest import TestCase, main, skipUnless


@skipUnless(os.environ.get("STR_SANDBOX") == "1", "set STR_SANDBOX=1 to call the STR sandbox")
class TestStrInstitution(TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.utils.user import exampleProject
        starkinfra.user = exampleProject

    def test_query_limit(self):
        institutions = list(starkinfra.strinstitution.query(limit=5))
        self.assertTrue(len(institutions) <= 5)

    def test_query_codes(self):
        institutions = list(starkinfra.strinstitution.query(codes=["341"]))
        for institution in institutions:
            self.assertEqual(institution.code, "341")


if __name__ == "__main__":
    main()
