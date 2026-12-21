from copy import deepcopy
from json import dumps, load
from os.path import dirname, join
from unittest.mock import MagicMock


def fakeResponse(body, status=200):
    response = MagicMock()
    response.status_code = status
    response.content = body if isinstance(body, bytes) else dumps(body).encode("utf-8")
    response.headers = {}
    return response


def fixture(slug, operation):
    with open(join(dirname(__file__), "fixtures", "{}.json".format(slug))) as file:
        return deepcopy(load(file)[operation])


sandboxBase = "https://sandbox.api.starkinfra.com/v2/"


def endpoint(url):
    return url.split("?")[0]
