from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrExternalRequest(Resource):
    """# StrExternalRequest object
    An STR External Request moves funds between your settlement account at the BCB and a client account held at another institution.
    When you initialize a StrExternalRequest, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the objects
    to the Stark Infra API and returns the list of created objects.
    ## Parameters (required):
    - amount [integer]: amount in cents. ex: 1234 (R$ 12.34)
    - external_id [string]: unique id of your choice. A repeated external_id is rejected with repeatedExternalId, which makes the call idempotent. After an unknown error, repeat the same external_id when trying again. On repeatedExternalId after a retry, the entity already exists: do not create it again with a new external_id. Call query(external_ids=[...]) with the batch's external_ids and resend only the missing ones, with their same external_ids. ex: "my-external-1"
    - bank_code [string]: bank code (up to 3 digits) or ISPB (8 digits) of the institution that holds the client account. Must be registered at the BCB. It is stored as the receiver_bank_code, in ISPB. On returned entities, bank_code is your institution's ISPB and the destination is in receiver_bank_code: never rebuild a request from a returned entity's bank_code. ex: "341"
    - account_number [string]: account number of the client account. The check digit is accepted after a hyphen and returned concatenated: "12345-6" becomes "123456". ex: "12345-6"
    - branch_code [string]: branch code of the client account. A check digit sent after a hyphen is dropped: "0001-5" becomes "0001". ex: "0001"
    - account_type [string]: account type of the client account. Options: "checking", "savings", "payment", "salary", "escrow"
    - name [string]: full name of the client account holder. Longer names are truncated to 80 characters, with no error. Accents and characters outside the SPB set are removed. ex: "Stark Bank S.A."
    - tax_id [string]: CPF or CNPJ of the client account holder. ex: "20.018.183/0001-80"
    ## Parameters (optional):
    - description [string, default None]: free text describing the operation. Up to 200 characters. ex: "Treasury withdrawal"
    - tags [list of strings, default None]: list of strings to tag the entity and filter it later. ex: ["treasury"]
    ## Attributes (return-only):
    - id [string]: unique id of the external request. ex: "6613931466260480"
    - status [string]: current status of the external request. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - sender_bank_code [string]: ISPB of the sending institution. ex: "20018183"
    - receiver_bank_code [string]: ISPB of the receiving institution. ex: "60701190"
    - bacen_id [string]: unique operation number (NUOp) of the STR message that carried the operation. ex: "20018183202201010000004"
    - end_to_end_id [string]: STR control number (NumCtrlSTR) that identifies the operation. ex: "STR20220101000000004"
    - flow [string]: direction of the operation. Options: "in" (received), "out" (sent)
    - bank_code [string]: ISPB of your institution. Overwrites the bank_code sent on creation; the destination is in receiver_bank_code. ex: "20018183"
    - created [datetime.datetime]: creation datetime for the StrExternalRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrExternalRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, amount, external_id, bank_code, account_number, branch_code, account_type, name, tax_id,
                 description=None, tags=None, id=None, status=None, sender_bank_code=None, receiver_bank_code=None,
                 bacen_id=None, end_to_end_id=None, flow=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.external_id = external_id
        self.bank_code = bank_code
        self.account_number = account_number
        self.branch_code = branch_code
        self.account_type = account_type
        self.name = name
        self.tax_id = tax_id
        self.description = description
        self.tags = tags
        self.status = status
        self.sender_bank_code = sender_bank_code
        self.receiver_bank_code = receiver_bank_code
        self.bacen_id = bacen_id
        self.end_to_end_id = end_to_end_id
        self.flow = flow
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrExternalRequest, "name": "StrExternalRequest"}


def create(requests, user=None):
    """# Create StrExternalRequests
    Send a list of StrExternalRequest objects for creation at the Stark Infra API
    ## Parameters (required):
    - requests [list of StrExternalRequest objects]: list of StrExternalRequest objects to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrExternalRequest objects with updated attributes
    """
    return rest.post_multi(resource=_resource, entities=requests, user=user)


def get(id, user=None):
    """# Retrieve a specific StrExternalRequest
    Receive a single StrExternalRequest object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "6613931466260480"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrExternalRequest object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None,
          external_ids=None, tags=None, user=None):
    """# Retrieve StrExternalRequests
    Receive a generator of StrExternalRequest objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["6613931466260480", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-external-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["treasury"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrExternalRequest objects with updated attributes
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
    """# Retrieve paged StrExternalRequests
    Receive a list of up to 100 StrExternalRequest objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["6613931466260480", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-external-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["treasury"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrExternalRequest objects with updated attributes
    - cursor to retrieve the next page of StrExternalRequest objects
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
