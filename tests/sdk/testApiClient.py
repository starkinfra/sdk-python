import os
import starkinfra
from json import dumps
from runpy import run_path
from unittest import TestCase, main
from unittest.mock import MagicMock, patch
from starkcore.error import InputErrors


private_key, _ = starkinfra.key.create()


def exampleApiClient(workspace_id=None):
    return starkinfra.ApiClient(
        environment="sandbox",
        id="5656565656565656",
        private_key=private_key,
        workspace_id=workspace_id,
    )


def fakeResponse(status_code, content):
    response = MagicMock()
    response.status_code = status_code
    response.content = dumps(content).encode("utf-8")
    response.headers = {}
    return response


def fakeBalanceResponse():
    return fakeResponse(status_code=200, content={
        "balances": [{"id": "5656565656565656", "amount": 200, "currency": "BRL", "updated": "2020-03-10T10:30:00.000000+00:00"}],
        "cursor": None,
    })


class TestApiClientAccessId(TestCase):

    def test_without_workspace(self):
        self.assertEqual(exampleApiClient().access_id(), "api-client/5656565656565656")

    def test_with_workspace(self):
        api_client = exampleApiClient(workspace_id="4848484848484848")
        self.assertEqual(api_client.access_id(), "api-client/5656565656565656/workspace/4848484848484848")


class TestApiClientReplace(TestCase):

    def test_success(self):
        api_client = exampleApiClient()
        replaced = starkinfra.ApiClient.replace(api_client, "1212121212121212")
        self.assertIsInstance(replaced, starkinfra.ApiClient)
        self.assertEqual(replaced.access_id(), "api-client/5656565656565656/workspace/1212121212121212")
        self.assertEqual(replaced.environment, api_client.environment)
        self.assertEqual(replaced.pem, api_client.pem)
        self.assertIsNone(api_client.workspace_id)


# Only the outgoing HTTP call is replaced here: request building and signing run for real.
class TestApiClientRequest(TestCase):

    def test_user_parameter(self):
        api_client = exampleApiClient(workspace_id="4848484848484848")
        with patch("starkcore.utils.rest.get", return_value=fakeBalanceResponse()) as sent:
            pix_balance = starkinfra.pixbalance.get(user=api_client)
        self.assertEqual(sent.call_args.kwargs["headers"]["Access-Id"], api_client.access_id())
        self.assertEqual(pix_balance.amount, 200)

    def test_default_user(self):
        api_client = exampleApiClient()
        with patch.object(starkinfra, "user", api_client):
            with patch("starkcore.utils.rest.get", return_value=fakeBalanceResponse()) as sent:
                starkinfra.pixbalance.get()
        self.assertEqual(sent.call_args.kwargs["headers"]["Access-Id"], api_client.access_id())

    def test_fail_refused_by_api(self):
        response = fakeResponse(status_code=400, content={
            "errors": [{"code": "invalidCredentials", "message": "Invalid credentials"}],
        })
        with patch("starkcore.utils.rest.get", return_value=response) as sent:
            with self.assertRaises(InputErrors) as context:
                starkinfra.pixbalance.get(user=exampleApiClient(workspace_id="4848484848484848"))
        self.assertEqual([error.code for error in context.exception.errors], ["invalidCredentials"])
        sent.assert_called_once()


# The file is executed apart from the imported module, so the users of the other tests are not replaced.
class TestApiClientExampleUser(TestCase):

    def loadExampleApiClient(self, **variables):
        environ = {
            "SANDBOX_BANK_CODE": "1",
            "SANDBOX_TEMPLATE_ID": "1",
            "SANDBOX_INFRA_ID": "5656565656565656",
            "SANDBOX_INFRA_PRIVATE_KEY": private_key,
            "SANDBOX_ORGANIZATION_ID": "5656565656565656",
            "SANDBOX_ORGANIZATION_PRIVATE_KEY": private_key,
        }
        environ.update(variables)
        with patch.dict(os.environ, environ, clear=True):
            return run_path("tests/utils/user.py")["exampleApiClient"]

    def test_missing_variables(self):
        self.assertIsNone(self.loadExampleApiClient())
        self.assertIsNone(self.loadExampleApiClient(SANDBOX_API_CLIENT_ID="5656565656565656"))
        self.assertIsNone(self.loadExampleApiClient(SANDBOX_API_CLIENT_PRIVATE_KEY=private_key))

    def test_empty_variables(self):
        self.assertIsNone(self.loadExampleApiClient(
            SANDBOX_API_CLIENT_ID="",
            SANDBOX_API_CLIENT_PRIVATE_KEY=private_key,
        ))
        self.assertIsNone(self.loadExampleApiClient(
            SANDBOX_API_CLIENT_ID="5656565656565656",
            SANDBOX_API_CLIENT_PRIVATE_KEY="",
        ))

    def test_defined_variables(self):
        api_client = self.loadExampleApiClient(
            SANDBOX_API_CLIENT_ID="5656565656565656",
            SANDBOX_API_CLIENT_PRIVATE_KEY=private_key,
        )
        self.assertEqual(api_client.access_id(), "api-client/5656565656565656")


if __name__ == '__main__':
    main()
