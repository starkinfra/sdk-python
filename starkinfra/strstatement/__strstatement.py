from datetime import date, datetime
from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_datetime_string


class StrStatement(Resource):
    """# StrStatement object
    An STR Statement is the statement of one of your treasury accounts at the BCB for a given movement date.
    It is created with status "created" and filled asynchronously as STR returns its chunks.
    Once it reaches "success", download it with csv or chunk.
    When you initialize a StrStatement, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the object
    to the Stark Infra API and returns the created object.
    ## Parameters (required):
    - type [string]: treasury account to be reported. Options: "settlement", "electronic"
    - after [datetime.datetime or string]: start of the window, in ISO 8601. It must be a date-time on the same day as before and not in the future. A naive datetime is read as UTC and an aware one is converted to UTC. Dates are rejected. Strings must use the +00:00 offset. Sent with second precision. ex: datetime.datetime(2022, 1, 1, 0, 0, 0)
    - before [datetime.datetime or string]: end of the window, in ISO 8601. It must be a date-time on the same day as after and not in the future. A naive datetime is read as UTC and an aware one is converted to UTC. Dates are rejected. Strings must use the +00:00 offset. Sent with second precision. ex: datetime.datetime(2022, 1, 1, 23, 59, 59)
    ## Attributes (return-only):
    - id [string]: unique id of the statement. ex: "9902000000000001"
    - status [string]: current status of the statement. Options: "created", "processing", "success", "failed"
    - initial_balance [integer]: balance in cents at the start of the window. None until the statement is filled. ex: 199998765432
    - final_balance [integer]: balance in cents at the end of the window. None until the statement is filled. ex: 200003838226
    - transaction_count [integer]: number of transactions in the statement. ex: 1428
    - chunk_count [integer]: number of chunks the statement was split into. ex: 3
    - created [datetime.datetime]: creation datetime for the StrStatement. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrStatement. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, type, after, before, id=None, status=None, initial_balance=None, final_balance=None,
                 transaction_count=None, chunk_count=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.type = type
        self.after = _check_window(after)
        self.before = _check_window(before)
        self.status = status
        self.initial_balance = initial_balance
        self.final_balance = final_balance
        self.transaction_count = transaction_count
        self.chunk_count = chunk_count
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrStatement, "name": "StrStatement"}


def create(statement, user=None):
    """# Create a StrStatement
    Ask STR for the statement of one treasury account over a time window.
    The SDK requires the window and converts and checks its format right before sending it, including values
    assigned after the StrStatement was built, and never changes the object you pass; the API checks the
    same-day and future rules.
    ## Parameters (required):
    - statement [StrStatement object or dictionary]: StrStatement object (type, after, before) to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrStatement object with updated attributes
    """
    statement = StrStatement(**statement) if isinstance(statement, dict) else statement
    # rebuilt from its request fields (type, after, before) so a window assigned after construction is checked and
    # converted, and return-only fields are not sent
    statement = StrStatement(type=statement.type, after=statement.after, before=statement.before)
    if statement.after is None or statement.before is None:
        raise ValueError("after and before are required")
    return rest.post_single(resource=_resource, entity=statement, user=user)


def get(id, user=None):
    """# Retrieve a specific StrStatement
    Receive a single StrStatement object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "9902000000000001"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrStatement object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, user=None):
    """# Retrieve StrStatements
    Receive a generator of StrStatement objects previously created in the Stark Infra API, most recent first
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrStatement objects with updated attributes
    """
    return rest.get_stream(resource=_resource, limit=limit, user=user)


def page(cursor=None, limit=None, user=None):
    """# Retrieve paged StrStatements
    Receive a list of up to 100 StrStatement objects previously created in the Stark Infra API, most recent first, and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrStatement objects with updated attributes
    - cursor to retrieve the next page of StrStatement objects
    """
    return rest.get_page(resource=_resource, cursor=cursor, limit=limit, user=user)


def csv(id, user=None):
    """# Download a StrStatement as .csv
    Get every chunk of a StrStatement concatenated into a single gzipped CSV attachment. The header row of each chunk after the first is stripped.
    The StrStatement must have reached status "success". The bytes are returned exactly as received.
    ## Parameters (required):
    - id [string]: object unique id. ex: "9902000000000001"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - bytes of the StrStatement as a .csv file, gzip-compressed unless the HTTP client already decoded it, exactly as received
    """
    return rest.get_content(resource=_resource, id=id, sub_resource_name="csv", user=user)


def chunk(id, number, user=None):
    """# Download one chunk of a StrStatement
    Get a single gzipped chunk of a StrStatement. Chunks are numbered from 1 up to the StrStatement's chunk_count.
    The StrStatement must have reached status "success". The bytes are returned exactly as received.
    ## Parameters (required):
    - id [string]: object unique id. ex: "9902000000000001"
    - number [integer]: chunk number, from 1 up to the StrStatement's chunk_count. ex: 1
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - bytes of one chunk of the StrStatement in .csv format, gzip-compressed unless the HTTP client already decoded it, exactly as received
    """
    return rest.get_content(
        resource=_resource,
        id=id,
        sub_resource_name="chunk/{number}".format(number=number),
        user=user,
    )


def _check_window(value):
    # starkcore sends every datetime as UTC without converting it, and a date as midnight: both would
    # silently move the window, so an aware value is converted here and a date is rejected.
    if value is None:
        return None
    if isinstance(value, datetime):
        offset = value.utcoffset()
        utc = value if offset is None else value.replace(tzinfo=None) - offset
        return datetime.combine(utc.date(), utc.time())
    if isinstance(value, date):
        window, kind = value, date
    else:
        window, kind = check_datetime_string(value)
    if kind == date:
        raise ValueError("after and before must be date-times, not dates")
    return window
