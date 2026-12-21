from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrInternalRequestScheduler(Resource):
    """# StrInternalRequestScheduler object
    An STR Internal Request Scheduler registers at the BCB an automatic movement of funds between your own treasury accounts.
    Each institution holds a single scheduler: the API rejects the creation if one already exists, or while another is still being registered.
    The scheduler is created with status "created" and changes only reflect on the stored object once the BCB confirms them; follow the transition through the logs.
    When you initialize a StrInternalRequestScheduler, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the object
    to the Stark Infra API and returns the created object.
    For each account (settlement and electronic), percentage and amount are mutually exclusive, and at least one of the four parameters must be sent.
    The SDK does not check either rule: the API does. Percentages are sent as strings and amounts in cents as integers, exactly as you pass them.
    On the returned object, the side that is not used comes back as "" (percentage) or 0 (amount).
    The API refuses to get a scheduler while it is "created" (not yet confirmed by the BCB) or while an update is pending.
    Follow it through the query function and the logs meanwhile.
    ## Parameters (optional):
    - settlement_percentage [string, default None]: percentage of the settlement account balance to move, as a string between "0" and "100". Mutually exclusive with settlement_amount. ex: "80"
    - settlement_amount [integer, default None]: amount in cents to move from the settlement account. Mutually exclusive with settlement_percentage. ex: 1000000 (R$ 10000.00)
    - electronic_percentage [string, default None]: percentage of the electronic account balance to move, as a string between "0" and "100". Mutually exclusive with electronic_amount. ex: "50"
    - electronic_amount [integer, default None]: amount in cents to move from the electronic account. Mutually exclusive with electronic_percentage. ex: 1000000 (R$ 10000.00)
    ## Attributes (return-only):
    - id [string]: unique id of the scheduler. ex: "5629499534213120"
    - bank_code [string]: ISPB of your institution. ex: "20018183"
    - status [string]: current status of the scheduler. Options: "created", "active", "failed"
    - created [datetime.datetime]: creation datetime for the StrInternalRequestScheduler. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrInternalRequestScheduler. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, settlement_percentage=None, settlement_amount=None, electronic_percentage=None,
                 electronic_amount=None, id=None, bank_code=None, status=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.settlement_percentage = settlement_percentage
        self.settlement_amount = settlement_amount
        self.electronic_percentage = electronic_percentage
        self.electronic_amount = electronic_amount
        self.bank_code = bank_code
        self.status = status
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrInternalRequestScheduler, "name": "StrInternalRequestScheduler"}


def create(scheduler, user=None):
    """# Create a StrInternalRequestScheduler
    Register at the BCB an automatic movement of funds between your treasury accounts.
    Each institution holds a single scheduler. The API rejects the call if one already exists or is still being registered.
    There is no external_id: after an unknown error, query the schedulers before calling again.
    Once it exists, use update to change it.
    Only the four creation fields are sent: a scheduler read from the API can be passed back, and its return-only fields are dropped.
    ## Parameters (required):
    - scheduler [StrInternalRequestScheduler object or dictionary]: StrInternalRequestScheduler object to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrInternalRequestScheduler object with updated attributes
    """
    scheduler = StrInternalRequestScheduler(**scheduler) if isinstance(scheduler, dict) else scheduler
    # rebuilt from its creation fields so return-only fields are not sent
    scheduler = StrInternalRequestScheduler(
        settlement_percentage=scheduler.settlement_percentage,
        settlement_amount=scheduler.settlement_amount,
        electronic_percentage=scheduler.electronic_percentage,
        electronic_amount=scheduler.electronic_amount,
    )
    return rest.post_single(resource=_resource, entity=scheduler, user=user)


def get(id, user=None):
    """# Retrieve a specific StrInternalRequestScheduler
    Receive a single StrInternalRequestScheduler object previously created in the Stark Infra API by its id.
    The API refuses the request while the scheduler is "created" or an update is pending.
    ## Parameters (required):
    - id [string]: object unique id. ex: "5629499534213120"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrInternalRequestScheduler object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, user=None):
    """# Retrieve StrInternalRequestSchedulers
    Receive a generator of StrInternalRequestScheduler objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created only after specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created only before specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "active", "failed"
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrInternalRequestScheduler objects with updated attributes
    """
    return rest.get_stream(
        resource=_resource,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        status=status,
        user=user,
    )


def page(cursor=None, limit=None, after=None, before=None, status=None, user=None):
    """# Retrieve paged StrInternalRequestSchedulers
    Receive a list of up to 100 StrInternalRequestScheduler objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created only after specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created only before specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "active", "failed"
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrInternalRequestScheduler objects with updated attributes
    - cursor to retrieve the next page of StrInternalRequestScheduler objects
    """
    return rest.get_page(
        resource=_resource,
        cursor=cursor,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        status=status,
        user=user,
    )


def update(id, settlement_percentage=None, settlement_amount=None, electronic_percentage=None, electronic_amount=None,
           user=None):
    """# Update a StrInternalRequestScheduler
    The update replaces the whole configuration: send every field you want to keep, because any field you omit is removed from the scheduler.
    Passing None is the same as omitting the field. A scheduler read from the API returns the unused side as "" and 0: pass only the value in use for each account, never both. Calling update with no field sends an empty body: by the documented rule it would remove the configuration of both accounts, but how the API handles an update with no field is not confirmed yet, so always send the configuration you want to keep.
    The change is queued to the BCB and takes effect only once the BCB confirms it; follow it through the logs.
    For each account, percentage and amount are mutually exclusive, as on creation. The SDK sends exactly the fields you inform and does not check the rule: the API does.
    The API refuses the update while the scheduler is "created" (not yet confirmed by the BCB) and while a previous update is still pending.
    There is no external_id. After an unknown error, before calling again, look for an "updating" log of this scheduler (log.query with scheduler_ids) created after your call and whose snapshot carries the configuration you sent: an older "updating" log does not confirm your call. A refusal because an update is pending can mean your earlier call was accepted.
    ## Parameters (required):
    - id [string]: object unique id. ex: "5629499534213120"
    ## Parameters (optional):
    - settlement_percentage [string, default None]: percentage of the settlement account balance to move, as a string between "0" and "100". Mutually exclusive with settlement_amount. ex: "80"
    - settlement_amount [integer, default None]: amount in cents to move from the settlement account. Mutually exclusive with settlement_percentage. ex: 1000000 (R$ 10000.00)
    - electronic_percentage [string, default None]: percentage of the electronic account balance to move, as a string between "0" and "100". Mutually exclusive with electronic_amount. ex: "50"
    - electronic_amount [integer, default None]: amount in cents to move from the electronic account. Mutually exclusive with electronic_percentage. ex: 1000000 (R$ 10000.00)
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrInternalRequestScheduler object with updated attributes
    """
    payload = {
        "settlement_percentage": settlement_percentage,
        "settlement_amount": settlement_amount,
        "electronic_percentage": electronic_percentage,
        "electronic_amount": electronic_amount,
    }
    return rest.patch_id(resource=_resource, id=id, payload=payload, user=user)
