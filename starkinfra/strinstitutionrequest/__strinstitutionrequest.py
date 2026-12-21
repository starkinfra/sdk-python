from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrInstitutionRequest(Resource):
    """# StrInstitutionRequest object
    An STR Institution Request transfers funds from your settlement account directly to another participant's account, for an operational reason.
    When you initialize a StrInstitutionRequest, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the objects
    to the Stark Infra API and returns the list of created objects.
    ## Parameters (required):
    - amount [integer]: amount in cents. ex: 1234 (R$ 12.34)
    - external_id [string]: unique id of your choice. A repeated external_id is rejected with repeatedExternalId, which makes the call idempotent. After an unknown error, repeat the same external_id when trying again. On repeatedExternalId after a retry, the entity already exists: do not create it again with a new external_id. Call query(external_ids=[...]) with the batch's external_ids and resend only the missing ones, with their same external_ids. ex: "my-institution-1"
    - bank_code [string]: bank code (up to 3 digits) or ISPB (8 digits) of the receiving institution. Must be registered at the BCB. It is stored as the receiver_bank_code, in ISPB. On returned entities, bank_code is your institution's ISPB and the destination is in receiver_bank_code: never rebuild a request from a returned entity's bank_code. ex: "341"
    - reason [string]: reason for the transfer. Options: "settlementCorrection", "governmentPayment", "brokerPayment", "timeGridContingency", "rcoPayment", "serviceFee", "fraud", "receivableFactoring", "chargeback", "tirPayment", "other"
    ## Parameters (optional):
    - reconciliation_id [string, default None]: reconciliation id of your choice. Up to 25 characters. ex: "adj-0001"
    - description [string, default None]: free text describing the operation. Up to 200 characters. ex: "Settlement adjustment"
    - tags [list of strings, default None]: list of strings to tag the entity and filter it later. ex: ["settlement"]
    ## Attributes (return-only):
    - id [string]: unique id of the institution request. ex: "5436617009618944"
    - status [string]: current status of the institution request. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - sender_bank_code [string]: ISPB of the sending institution. ex: "20018183"
    - receiver_bank_code [string]: ISPB of the receiving institution. ex: "60701190"
    - bank_code [string]: ISPB of your institution. Overwrites the bank_code sent on creation; the destination is in receiver_bank_code. ex: "20018183"
    - bacen_id [string]: unique operation number (NUOp) of the STR message that carried the operation. ex: "20018183202201010000005"
    - end_to_end_id [string]: STR control number (NumCtrlSTR) that identifies the operation. ex: "STR20220101000000005"
    - flow [string]: direction of the operation. Options: "in" (received), "out" (sent)
    - created [datetime.datetime]: creation datetime for the StrInstitutionRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrInstitutionRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, amount, external_id, bank_code, reason, reconciliation_id=None, description=None, tags=None,
                 id=None, status=None, sender_bank_code=None, receiver_bank_code=None, bacen_id=None,
                 end_to_end_id=None, flow=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.external_id = external_id
        self.bank_code = bank_code
        self.reason = reason
        self.reconciliation_id = reconciliation_id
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


_resource = {"class": StrInstitutionRequest, "name": "StrInstitutionRequest"}


def create(requests, user=None):
    """# Create StrInstitutionRequests
    Send a list of StrInstitutionRequest objects for creation at the Stark Infra API
    ## Parameters (required):
    - requests [list of StrInstitutionRequest objects]: list of StrInstitutionRequest objects to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrInstitutionRequest objects with updated attributes
    """
    return rest.post_multi(resource=_resource, entities=requests, user=user)


def get(id, user=None):
    """# Retrieve a specific StrInstitutionRequest
    Receive a single StrInstitutionRequest object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "5436617009618944"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrInstitutionRequest object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None,
          external_ids=None, tags=None, user=None):
    """# Retrieve StrInstitutionRequests
    Receive a generator of StrInstitutionRequest objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5436617009618944", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-institution-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["settlement"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrInstitutionRequest objects with updated attributes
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
    """# Retrieve paged StrInstitutionRequests
    Receive a list of up to 100 StrInstitutionRequest objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5436617009618944", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-institution-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["settlement"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrInstitutionRequest objects with updated attributes
    - cursor to retrieve the next page of StrInstitutionRequest objects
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
