import starkinfra
from copy import deepcopy
from json import dumps, load
from inspect import signature
from os.path import dirname, join
from unittest.mock import MagicMock
from ellipticcurve import PrivateKey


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


filters = {
    "limit": 10,
    "after": "2022-01-01",
    "before": "2022-01-02",
    "status": ["success"],
    "ids": ["1"],
    "end_to_end_ids": ["E1"],
    "external_ids": ["x"],
    "tags": ["t"],
}

camelFilters = {
    "limit": ["10"],
    "after": ["2022-01-01"],
    "before": ["2022-01-02"],
    "status": ["success"],
    "ids": ["1"],
    "endToEndIds": ["E1"],
    "externalIds": ["x"],
    "tags": ["t"],
}


def exampleUser():
    return starkinfra.Project(environment="sandbox", id="1000000000000001", private_key=PrivateKey().toPem())


def parameters(function):
    return list(signature(function).parameters)
