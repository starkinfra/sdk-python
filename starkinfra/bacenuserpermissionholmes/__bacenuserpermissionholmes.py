from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class BacenUserPermissionHolmes(Resource):
    """# BacenUserPermissionHolmes object
    A BacenUserPermissionHolmes queries the permissions a tax id holds at the BCB.
    It is created with status "created" and resolved asynchronously; the answer lands in status, result and permissions.
    When you initialize a BacenUserPermissionHolmes, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the objects
    to the Stark Infra API and returns the list of created objects.
    ## Parameters (required):
    - tax_id [string]: CPF or CNPJ to be queried. ex: "012.345.678-90"
    ## Parameters (optional):
    - tags [list of strings, default None]: list of strings for reference when searching for BacenUserPermissionHolmes. ex: ["onboarding-check-0001"]
    ## Attributes (return-only):
    - id [string]: unique id of the permission query. ex: "5203062548709376"
    - bank_code [string]: ISPB of your institution. ex: "20018183"
    - status [string]: current status of the query. Options: "created", "solving", "solved", "failed"
    - result [string]: whether the BCB found the tax id. Options: "found", "notFound". Empty until the query is solved.
    - permissions [list of dictionaries]: permissions returned by the BCB, kept exactly as the API sends them. Each item has a "type" ("account", "representative") and a "result" ("allowed", "notAllowed"). ex: [{"type": "account", "result": "allowed"}]
    - created [datetime.datetime]: creation datetime for the BacenUserPermissionHolmes. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the BacenUserPermissionHolmes. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, tax_id, tags=None, id=None, bank_code=None, status=None, result=None, permissions=None,
                 created=None, updated=None):
        Resource.__init__(self, id=id)

        self.tax_id = tax_id
        self.tags = tags
        self.bank_code = bank_code
        self.status = status
        self.result = result
        self.permissions = permissions
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": BacenUserPermissionHolmes, "name": "BacenUserPermissionHolmes"}


def create(holmes, user=None):
    """# Create BacenUserPermissionHolmes
    Send a list of BacenUserPermissionHolmes objects for creation at the Stark Infra API
    There is no external_id. To find a create whose answer was lost, send a tag unique to the call and query by it before calling again.
    ## Parameters (required):
    - holmes [list of BacenUserPermissionHolmes objects]: list of BacenUserPermissionHolmes objects to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of BacenUserPermissionHolmes objects with updated attributes
    """
    return rest.post_multi(resource=_resource, entities=holmes, user=user)


def get(id, user=None):
    """# Retrieve a specific BacenUserPermissionHolmes
    Receive a single BacenUserPermissionHolmes object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "5203062548709376"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - BacenUserPermissionHolmes object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, tags=None, user=None):
    """# Retrieve BacenUserPermissionHolmes
    Receive a generator of BacenUserPermissionHolmes objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created only after specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created only before specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "solving", "solved", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5203062548709376", "5718398139318272"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["onboarding-check-0001"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of BacenUserPermissionHolmes objects with updated attributes
    """
    return rest.get_stream(
        resource=_resource,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        status=status,
        ids=ids,
        tags=tags,
        user=user,
    )


def page(cursor=None, limit=None, after=None, before=None, status=None, ids=None, tags=None, user=None):
    """# Retrieve paged BacenUserPermissionHolmes
    Receive a list of up to 100 BacenUserPermissionHolmes objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created only after specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created only before specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "solving", "solved", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5203062548709376", "5718398139318272"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["onboarding-check-0001"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of BacenUserPermissionHolmes objects with updated attributes
    - cursor to retrieve the next page of BacenUserPermissionHolmes objects
    """
    return rest.get_page(
        resource=_resource,
        cursor=cursor,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        status=status,
        ids=ids,
        tags=tags,
        user=user,
    )
