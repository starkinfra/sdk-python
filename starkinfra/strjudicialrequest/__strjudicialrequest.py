from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrJudicialRequest(Resource):
    """# StrJudicialRequest object
    An STR Judicial Request settles a judicial deposit ordered by a court decision.
    When you initialize a StrJudicialRequest, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the objects
    to the Stark Infra API and returns the list of created objects.
    ## Parameters (required):
    - amount [integer]: amount in cents. ex: 1234 (R$ 12.34)
    - external_id [string]: unique id of your choice. A repeated external_id is rejected with repeatedExternalId, which makes the call idempotent. After an unknown error, repeat the same external_id when trying again. On repeatedExternalId after a retry, the entity already exists: do not create it again with a new external_id. Call query(external_ids=[...]) with the batch's external_ids and resend only the missing ones, with their same external_ids. ex: "my-judicial-1"
    - reconciliation_id [string]: judicial identifier of the court order. Alphanumeric, up to 18 characters. ex: "0001234567890"
    - sender_name [string]: full name of the sender. Longer names are truncated to 80 characters, with no error. Accents and characters outside the SPB set are removed. ex: "Jamie Lannister"
    - sender_tax_id [string]: CPF or CNPJ of the sender. ex: "012.345.678-90"
    - receiver_bank_code [string]: bank code (up to 3 digits) or ISPB (8 digits) of the receiving institution. Must be registered at the BCB. It is stored and returned as the ISPB. ex: "001"
    ## Parameters (optional):
    - sender_account_number [string, default None]: account number of the sender. The check digit is accepted after a hyphen and returned concatenated: "76543-8" becomes "765438". ex: "76543-8"
    - sender_branch_code [string, default None]: branch code of the sender. A check digit sent after a hyphen is dropped: "1234-5" becomes "1234". ex: "1234"
    - sender_account_type [string, default None]: account type of the sender. Options: "checking", "savings", "payment", "salary", "escrow"
    - description [string, default None]: free text describing the operation. Up to 200 characters. ex: "Court order 0001234"
    - tags [list of strings, default None]: list of strings to tag the entity and filter it later. ex: ["court-order"]
    ## Attributes (return-only):
    - id [string]: unique id of the judicial request. ex: "4520103478542336"
    - status [string]: current status of the judicial request. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - sender_bank_code [string]: ISPB of the sending institution. ex: "20018183"
    - bacen_id [string]: unique operation number (NUOp) of the STR message that carried the operation. ex: "20018183202201010000006"
    - end_to_end_id [string]: STR control number (NumCtrlSTR) that identifies the operation. ex: "STR20220101000000006"
    - flow [string]: direction of the operation. Always "out" (sent)
    - bank_code [string]: ISPB of your institution. ex: "20018183"
    - created [datetime.datetime]: creation datetime for the StrJudicialRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrJudicialRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, amount, external_id, reconciliation_id, sender_name, sender_tax_id, receiver_bank_code,
                 sender_account_number=None, sender_branch_code=None, sender_account_type=None, description=None,
                 tags=None, id=None, status=None, sender_bank_code=None, bacen_id=None, end_to_end_id=None, flow=None,
                 bank_code=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.external_id = external_id
        self.reconciliation_id = reconciliation_id
        self.sender_name = sender_name
        self.sender_tax_id = sender_tax_id
        self.receiver_bank_code = receiver_bank_code
        self.sender_account_number = sender_account_number
        self.sender_branch_code = sender_branch_code
        self.sender_account_type = sender_account_type
        self.description = description
        self.tags = tags
        self.status = status
        self.sender_bank_code = sender_bank_code
        self.bacen_id = bacen_id
        self.end_to_end_id = end_to_end_id
        self.flow = flow
        self.bank_code = bank_code
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrJudicialRequest, "name": "StrJudicialRequest"}


def create(requests, user=None):
    """# Create StrJudicialRequests
    Send a list of StrJudicialRequest objects for creation at the Stark Infra API
    ## Parameters (required):
    - requests [list of StrJudicialRequest objects]: list of StrJudicialRequest objects to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrJudicialRequest objects with updated attributes
    """
    return rest.post_multi(resource=_resource, entities=requests, user=user)


def get(id, user=None):
    """# Retrieve a specific StrJudicialRequest
    Receive a single StrJudicialRequest object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "4520103478542336"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrJudicialRequest object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None,
          external_ids=None, tags=None, user=None):
    """# Retrieve StrJudicialRequests
    Receive a generator of StrJudicialRequest objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["4520103478542336", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-judicial-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["court-order"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrJudicialRequest objects with updated attributes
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
    """# Retrieve paged StrJudicialRequests
    Receive a list of up to 100 StrJudicialRequest objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["4520103478542336", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-judicial-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["court-order"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrJudicialRequest objects with updated attributes
    - cursor to retrieve the next page of StrJudicialRequest objects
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
