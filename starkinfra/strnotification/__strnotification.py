from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrNotification(Resource):
    """# StrNotification object
    An STR Notification is an operational event STR publishes to your institution: session opening and closing,
    published balances, time grid updates, participant updates and general communications.
    ## Attributes (return-only):
    - id [string]: unique id of the notification. ex: "4644337115725824"
    - bank_code [string]: ISPB of your institution. ex: "20018183"
    - type [string]: type of the event. Options: "strOpen", "strClose", "strBalance", "gridUpdate", "participantUpdate", "generalCommunication"
    - description [string]: description of the event. ex: "STR session opened"
    - metadata [dictionary]: event-specific data, such as the published balance on strBalance notifications.
    - reference_date [datetime.date]: movement date the event refers to. ex: datetime.date(2022, 1, 1)
    - created [datetime.datetime]: creation datetime for the StrNotification. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrNotification. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    """

    def __init__(self, id=None, bank_code=None, type=None, description=None, metadata=None, reference_date=None,
                 created=None, updated=None):
        Resource.__init__(self, id=id)

        self.bank_code = bank_code
        self.type = type
        self.description = description
        self.metadata = metadata
        self.reference_date = check_date(reference_date)
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrNotification, "name": "StrNotification"}


def get(id, user=None):
    """# Retrieve a specific StrNotification
    Receive a single StrNotification object previously received in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "4644337115725824"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrNotification object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, ids=None, reference_date=None, types=None, user=None):
    """# Retrieve StrNotifications
    Receive a generator of StrNotification objects previously received in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["4644337115725824", "5981626624917504"]
    - reference_date [datetime.date or string, default None]: filter by the movement date the events refer to. ex: datetime.date(2022, 1, 1)
    - types [list of strings, default None]: filter by notification types. Options: "strOpen", "strClose", "strBalance", "gridUpdate", "participantUpdate", "generalCommunication"
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrNotification objects with updated attributes
    """
    return rest.get_stream(
        resource=_resource,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        ids=ids,
        reference_date=check_date(reference_date),
        types=types,
        user=user,
    )


def page(cursor=None, limit=None, after=None, before=None, ids=None, reference_date=None, types=None, user=None):
    """# Retrieve paged StrNotifications
    Receive a list of up to 100 StrNotification objects previously received in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["4644337115725824", "5981626624917504"]
    - reference_date [datetime.date or string, default None]: filter by the movement date the events refer to. ex: datetime.date(2022, 1, 1)
    - types [list of strings, default None]: filter by notification types. Options: "strOpen", "strClose", "strBalance", "gridUpdate", "participantUpdate", "generalCommunication"
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrNotification objects with updated attributes
    - cursor to retrieve the next page of StrNotification objects
    """
    return rest.get_page(
        resource=_resource,
        cursor=cursor,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        ids=ids,
        reference_date=check_date(reference_date),
        types=types,
        user=user,
    )
