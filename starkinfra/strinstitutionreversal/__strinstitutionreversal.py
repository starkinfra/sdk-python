from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrInstitutionReversal(Resource):
    """# StrInstitutionReversal object
    An STR Institution Reversal returns, fully or partially, an Institution Request your institution received. It is also created when another participant reverses an Institution Request you sent.
    When you initialize a StrInstitutionReversal, the entity will not be automatically
    created in the Stark Infra API. The 'create' function sends the objects
    to the Stark Infra API and returns the list of created objects.
    ## Parameters (required):
    - amount [integer]: amount in cents. ex: 1234 (R$ 12.34)
    - external_id [string]: unique id of your choice. A repeated external_id is rejected with repeatedExternalId, which makes the call idempotent. After an unknown error, repeat the same external_id when trying again. On repeatedExternalId after a retry, the entity already exists: do not create it again with a new external_id. Call query(external_ids=[...]) with the batch's external_ids and resend only the missing ones, with their same external_ids. ex: "my-reversal-1"
    - end_to_end_id [string]: end-to-end id of the received operation being reversed. ex: "STR20220101000000001"
    - reason [string]: reason for the reversal. Options: "accountClosed", "invalidAccount", "invalidTaxId", "invalidOperation", "invalidOwnership", "invalidAmount", "difference", "fraud", "invalidJudicialDeposit", "outOfTime", "invalidContractId", "duplicatedAmount", "terrorism", "invalidDocument", "nationalTreasure", "bankOrder", "invalidReversal", "invalidCollectionDocument", "invalidDirectDeposit", "taxPaymentReversal", "collectionDifference", "notWithdrawn", "blockedTaxId", "invalidCurrency", "invalidBoletoAmount", "expiredBoleto", "invalidBarcodeDocument", "creditedAccountLimited", "invalidBarcode", "boletoAlreadyPaid", "boletoAlreadyPaidToday", "userRequested", "invalidBoletoDiscount", "invalidPayment", "invalidReceiver", "invalidReceiverTaxId", "invalidSenderTaxId", "boletoNotSent", "protestedBoleto", "invalidBoleto", "boletoDoesNotExist", "invalidAccountForOperation"
    ## Parameters (optional):
    - description [string, default None]: free text describing the operation. Up to 200 characters. ex: "Wrong account"
    - tags [list of strings, default None]: list of strings to tag the entity and filter it later. ex: ["reversals"]
    ## Attributes (return-only):
    - id [string]: unique id of the institution reversal. ex: "6280549418565632"
    - status [string]: current status of the institution reversal. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - sender_bank_code [string]: ISPB of the sending institution. ex: "20018183"
    - receiver_bank_code [string]: ISPB of the receiving institution. ex: "60701190"
    - bacen_id [string]: unique operation number (NUOp) of the STR message that carried the operation. ex: "20018183202201010000002"
    - return_id [string]: STR control number (NumCtrlSTR) assigned to the reversal itself. ex: "STR20220101000000002"
    - flow [string]: direction of the operation. Options: "in" (received), "out" (sent)
    - bank_code [string]: ISPB of your institution. ex: "20018183"
    - created [datetime.datetime]: creation datetime for the StrInstitutionReversal. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrInstitutionReversal. ex: datetime.datetime(2022, 1, 1, 0, 0, 2, 0)
    """

    def __init__(self, amount, external_id, end_to_end_id, reason, description=None, tags=None, id=None, status=None,
                 sender_bank_code=None, receiver_bank_code=None, bacen_id=None, return_id=None, flow=None,
                 bank_code=None, created=None, updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.external_id = external_id
        self.end_to_end_id = end_to_end_id
        self.reason = reason
        self.description = description
        self.tags = tags
        self.status = status
        self.sender_bank_code = sender_bank_code
        self.receiver_bank_code = receiver_bank_code
        self.bacen_id = bacen_id
        self.return_id = return_id
        self.flow = flow
        self.bank_code = bank_code
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrInstitutionReversal, "name": "StrInstitutionReversal"}


def create(reversals, user=None):
    """# Create StrInstitutionReversals
    Send a list of StrInstitutionReversal objects for creation at the Stark Infra API
    ## Parameters (required):
    - reversals [list of StrInstitutionReversal objects]: list of StrInstitutionReversal objects to be created in the API.
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrInstitutionReversal objects with updated attributes
    """
    return rest.post_multi(resource=_resource, entities=reversals, user=user)


def get(id, user=None):
    """# Retrieve a specific StrInstitutionReversal
    Receive a single StrInstitutionReversal object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "6280549418565632"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrInstitutionReversal object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None,
          external_ids=None, tags=None, user=None):
    """# Retrieve StrInstitutionReversals
    Receive a generator of StrInstitutionReversal objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["6280549418565632", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-reversal-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["reversals"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrInstitutionReversal objects with updated attributes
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
    """# Retrieve paged StrInstitutionReversals
    Receive a list of up to 100 StrInstitutionReversal objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your reversals.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "processing", "pending", "canceled", "success", "failed"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["6280549418565632", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: STR control numbers to filter retrieved objects. Max = 100. ex: ["STR20220101000000001"]
    - external_ids [list of strings, default None]: list of external ids to filter retrieved objects. Max = 100. ex: ["my-reversal-1"]
    - tags [list of strings, default None]: tags to filter retrieved objects. ex: ["reversals"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrInstitutionReversal objects with updated attributes
    - cursor to retrieve the next page of StrInstitutionReversal objects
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
