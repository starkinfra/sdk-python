from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrTedRequest(Resource):
    """# StrTedRequest object
    An STR TED Request is an Electronic Transfer Available (TED) sent to or received from another STR participant.
    Outbound requests are created with status "created" and queued for delivery to STR. Follow their progress through the logs.
    When you initialize a StrTedRequest, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the objects
    to the Stark Infra API and returns the list of created objects.
    ## Parameters (required):
    - amount [integer]: amount in cents. ex: 1234 (R$ 12.34)
    - external_id [string]: unique id of your choice. A repeated external_id is rejected with repeatedExternalId, which makes the call idempotent. After an unknown error, repeat the same external_id when trying again. On repeatedExternalId after a retry, the entity already exists: do not create it again with a new external_id. Call query(external_ids=[...]) with the batch's external_ids and resend only the missing ones, with their same external_ids. ex: "my-ted-1"
    - sender_account_number [string]: account number of the sender. The check digit is accepted after a hyphen and returned concatenated: "76543-8" becomes "765438". ex: "76543-8"
    - sender_branch_code [string]: branch code of the sender. A check digit sent after a hyphen is dropped: "1234-5" becomes "1234". ex: "1234"
    - sender_account_type [string]: account type of the sender. Options: "checking", "savings", "payment", "salary", "escrow"
    - sender_name [string]: full name of the sender. Longer names are truncated to 80 characters, with no error. Accents and characters outside the SPB set are removed. ex: "Jamie Lannister"
    - sender_tax_id [string]: CPF or CNPJ of the sender. ex: "012.345.678-90"
    - receiver_bank_code [string]: bank code (up to 3 digits) or ISPB (8 digits) of the receiving institution. Must be registered at the BCB. It is stored and returned as the ISPB. ex: "341"
    - receiver_account_number [string]: account number of the receiver. The check digit is accepted after a hyphen and returned concatenated: "12345-6" becomes "123456". ex: "12345-6"
    - receiver_branch_code [string]: branch code of the receiver. A check digit sent after a hyphen is dropped: "0001-5" becomes "0001". ex: "0001"
    - receiver_account_type [string]: account type of the receiver. Options: "checking", "savings", "payment", "salary", "escrow"
    - receiver_name [string]: full name of the receiver. Longer names are truncated to 80 characters, with no error. Accents and characters outside the SPB set are removed. ex: "Arya Stark"
    - receiver_tax_id [string]: CPF or CNPJ of the receiver. ex: "123.456.789-09"
    ## Parameters (optional):
    - description [string, default None]: free text describing the operation. Up to 200 characters. ex: "Invoice 1234"
    - tags [list of strings, default None]: list of strings to tag the entity and filter it later. ex: ["invoice-1234"]
    ## Attributes (return-only):
    - id [string]: unique id of the TED request. ex: "5155165527080960"
    - status [string]: current status of the TED request. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - sender_bank_code [string]: ISPB of the sending institution. ex: "20018183"
    - bacen_id [string]: unique operation number (NUOp) of the STR message that carried the operation. ex: "20018183202201010000001"
    - end_to_end_id [string]: STR control number (NumCtrlSTR) that identifies the operation. ex: "STR20220101000000001"
    - flow [string]: direction of the operation. Options: "in" (received), "out" (sent)
    - bank_code [string]: ISPB of your institution. ex: "20018183"
    - metadata [dictionary]: additional data informed by STR. On judicial TEDs received, it holds courtName, courtCode, courtCaseNumber, authorName and defendantName. Empty otherwise.
    - created [datetime.datetime]: creation datetime for the StrTedRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrTedRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, amount, external_id, sender_account_number, sender_branch_code, sender_account_type,
                 sender_name, sender_tax_id, receiver_bank_code, receiver_account_number, receiver_branch_code,
                 receiver_account_type, receiver_name, receiver_tax_id, description=None, tags=None, id=None,
                 status=None, sender_bank_code=None, bacen_id=None, end_to_end_id=None, flow=None, bank_code=None,
                 metadata=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.external_id = external_id
        self.sender_account_number = sender_account_number
        self.sender_branch_code = sender_branch_code
        self.sender_account_type = sender_account_type
        self.sender_name = sender_name
        self.sender_tax_id = sender_tax_id
        self.receiver_bank_code = receiver_bank_code
        self.receiver_account_number = receiver_account_number
        self.receiver_branch_code = receiver_branch_code
        self.receiver_account_type = receiver_account_type
        self.receiver_name = receiver_name
        self.receiver_tax_id = receiver_tax_id
        self.description = description
        self.tags = tags
        self.status = status
        self.sender_bank_code = sender_bank_code
        self.bacen_id = bacen_id
        self.end_to_end_id = end_to_end_id
        self.flow = flow
        self.bank_code = bank_code
        self.metadata = metadata
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrTedRequest, "name": "StrTedRequest"}


def create(requests, user=None):
    """# Create StrTedRequests
    Send a list of StrTedRequest objects for creation at the Stark Infra API
    ## Parameters (required):
    - requests [list of StrTedRequest objects]: list of StrTedRequest objects to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrTedRequest objects with updated attributes
    """
    return rest.post_multi(resource=_resource, entities=requests, user=user)


def get(id, user=None):
    """# Retrieve a specific StrTedRequest
    Receive a single StrTedRequest object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "5155165527080960"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrTedRequest object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None,
          external_ids=None, tags=None, user=None):
    """# Retrieve StrTedRequests
    Receive a generator of StrTedRequest objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5155165527080960", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-ted-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["invoice-1234"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrTedRequest objects with updated attributes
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
    """# Retrieve paged StrTedRequests
    Receive a list of up to 100 StrTedRequest objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5155165527080960", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-ted-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["invoice-1234"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrTedRequest objects with updated attributes
    - cursor to retrieve the next page of StrTedRequest objects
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
