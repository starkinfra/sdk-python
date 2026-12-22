from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime


class StrBalance(Resource):
    """# StrBalance object
    The StrBalance represents the current balance of your settlement and electronic accounts at the Central Bank of Brazil (BCB).
    Balances are refreshed periodically by balance queries answered by the BCB, so each one reflects the last value it returned.
    ## Attributes (return-only):
    - id [string]: unique id of the balance. ex: "9901000000000001"
    - amount [integer]: current balance amount in cents. ex: 1234 (R$ 12.34)
    - type [string]: treasury account the balance belongs to. Options: "settlement", "electronic"
    - currency [string]: currency of the balance amount. ex: "BRL"
    - updated [datetime.datetime]: latest update datetime for the StrBalance. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    """

    def __init__(self, id=None, amount=None, type=None, currency=None, updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.type = type
        self.currency = currency
        self.updated = check_datetime(updated)


_resource = {"class": StrBalance, "name": "StrBalance"}


def query(user=None):
    """# Retrieve StrBalances
    Receive a generator of StrBalance objects, one for each treasury account, retrieved from the Stark Infra API.
    This route is not paginated: it always returns every account at once.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrBalance objects with updated attributes
    """
    return rest.get_stream(resource=_resource, user=user)
