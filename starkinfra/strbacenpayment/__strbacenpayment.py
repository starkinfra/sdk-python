from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrBacenPayment(Resource):
    """# StrBacenPayment object
    An STR Bacen Payment pays a charge the BCB issued to your institution, identified by the endToEndId of the corresponding StrBacenPaymentRequest.
    Pay a charge issued by the BCB and queue the operation for delivery to STR.
    The external_id must be unique per participant.
    When you initialize a StrBacenPayment, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the objects
    to the Stark Infra API and returns the list of created objects.
    ## Parameters (required):
    - amount [integer]: amount in cents. ex: 1234 (R$ 12.34)
    - original_end_to_end_id [string]: end-to-end id of the Bacen payment request being paid. ex: "SLB20220101000000007"
    - external_id [string]: unique id of your choice. A repeated external_id is rejected with repeatedExternalId, which makes the call idempotent. After an unknown error, repeat the same external_id when trying again. On repeatedExternalId after a retry, the entity already exists: do not create it again with a new external_id. Call query(external_ids=[...]) with the batch's external_ids and resend only the missing ones, with their same external_ids. ex: "my-bacen-payment-1"
    ## Parameters (optional):
    - description [string, default None]: free text describing the operation. Up to 200 characters. ex: "STR fee"
    - tags [list of strings, default None]: list of strings to tag the entity and filter it later. ex: ["fees"]
    ## Attributes (return-only):
    - id [string]: unique id of the Bacen payment. ex: "6755684520968192"
    - bacen_id [string]: unique operation number (NUOp) of the STR message that carried the operation. ex: "20018183202201010000008"
    - end_to_end_id [string]: STR control number (NumCtrlSTR) that identifies the operation. ex: "STR20220101000000008"
    - status [string]: current status of the Bacen payment. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - created [datetime.datetime]: creation datetime for the StrBacenPayment. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrBacenPayment. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, amount, original_end_to_end_id, external_id, description=None, tags=None, id=None,
                 bacen_id=None, end_to_end_id=None, status=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.original_end_to_end_id = original_end_to_end_id
        self.external_id = external_id
        self.description = description
        self.tags = tags
        self.bacen_id = bacen_id
        self.end_to_end_id = end_to_end_id
        self.status = status
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrBacenPayment, "name": "StrBacenPayment"}


def create(payments, user=None):
    """# Create StrBacenPayments
    Send a list of StrBacenPayment objects for creation at the Stark Infra API
    ## Parameters (required):
    - payments [list of StrBacenPayment objects]: list of StrBacenPayment objects to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrBacenPayment objects with updated attributes
    """
    return rest.post_multi(resource=_resource, entities=payments, user=user)


def get(id, user=None):
    """# Retrieve a specific StrBacenPayment
    Receive a single StrBacenPayment object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "6755684520968192"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrBacenPayment object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None,
          external_ids=None, tags=None, user=None):
    """# Retrieve StrBacenPayments
    Receive a generator of StrBacenPayment objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["6755684520968192", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000008"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-bacen-payment-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["fees"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrBacenPayment objects with updated attributes
    """
    return rest.get_stream(
        resource=_resource,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        status=status,
        ids=ids,
        end_to_end_ids=end_to_end_ids,
        external_ids=external_ids,
        tags=tags,
        user=user,
    )


def page(cursor=None, limit=None, after=None, before=None, status=None, ids=None,
         end_to_end_ids=None, external_ids=None, tags=None, user=None):
    """# Retrieve paged StrBacenPayments
    Receive a list of up to 100 StrBacenPayment objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["6755684520968192", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000008"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-bacen-payment-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["fees"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrBacenPayment objects with updated attributes
    - cursor to retrieve the next page of StrBacenPayment objects
    """
    return rest.get_page(
        resource=_resource,
        cursor=cursor,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        status=status,
        ids=ids,
        end_to_end_ids=end_to_end_ids,
        external_ids=external_ids,
        tags=tags,
        user=user,
    )
