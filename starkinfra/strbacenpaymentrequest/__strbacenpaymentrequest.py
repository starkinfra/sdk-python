from ..utils import rest
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date


class StrBacenPaymentRequest(Resource):
    """# StrBacenPaymentRequest object
    An STR Bacen Payment Request is a charge the BCB issues to your institution.
    It is created by inbound STR messages, so the resource is read only. Pay it through StrBacenPayment.
    ## Attributes (return-only):
    - id [string]: unique id of the Bacen payment request. ex: "5981626624917504"
    - amount [integer]: amount in cents. ex: 12050 (R$ 120.50)
    - bacen_id [string]: unique operation number (NUOp) of the STR message that carried the operation. ex: "20018183202201010000007"
    - end_to_end_id [string]: SLB control number (NumCtrlSLB) that identifies the charge. Use it as the original_end_to_end_id to pay it. ex: "SLB20220101000000007"
    - reference_id [string]: SLB control number of the original operation the charge refers to (NumCtrlSLBOr), when informed.
    - reference_tax_id [string]: CNPJ of the agreement holder (CNPJConv), when informed.
    - due [datetime.datetime]: due date of the charge, informed by the BCB, as the end of the due day. ex: datetime.datetime(2022, 1, 10, 23, 59, 59, 999999)
    - description [string]: free text describing the operation. ex: "STR fee"
    - reason [string]: reason for the charge. Options: "financialStrFee", "nonFinancialStrFee", "settlementBacenFee", "sisbacenSettlementFee", "nonFinancialSisbacenFee", "other"
    - account_number [string]: number of the account to be debited, when informed.
    - account_type [string]: type of the account to be debited, when informed.
    - branch_code [string]: branch code of the account to be debited, when informed.
    - bank_code [string]: ISPB of your institution. ex: "20018183"
    - tax_id [string]: CPF or CNPJ of the debited client, when informed. ex: "20.018.183/0001-80"
    - status [string]: current status of the Bacen payment request. Options: "created", "canceled"
    - created [datetime.datetime]: creation datetime for the StrBacenPaymentRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    - updated [datetime.datetime]: latest update datetime for the StrBacenPaymentRequest. ex: datetime.datetime(2022, 1, 1, 0, 0, 0, 0)
    """

    def __init__(self, id=None, amount=None, bacen_id=None, end_to_end_id=None, reference_id=None,
                 reference_tax_id=None, due=None, description=None, reason=None, account_number=None,
                 account_type=None, branch_code=None, bank_code=None, tax_id=None, status=None, created=None,
                 updated=None):
        Resource.__init__(self, id=id)

        self.amount = amount
        self.bacen_id = bacen_id
        self.end_to_end_id = end_to_end_id
        self.reference_id = reference_id
        self.reference_tax_id = reference_tax_id
        self.due = check_datetime(due)
        self.description = description
        self.reason = reason
        self.account_number = account_number
        self.account_type = account_type
        self.branch_code = branch_code
        self.bank_code = bank_code
        self.tax_id = tax_id
        self.status = status
        self.created = check_datetime(created)
        self.updated = check_datetime(updated)


_resource = {"class": StrBacenPaymentRequest, "name": "StrBacenPaymentRequest"}


def get(id, user=None):
    """# Retrieve a specific StrBacenPaymentRequest
    Receive a single StrBacenPaymentRequest object previously received in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "5981626624917504"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - StrBacenPaymentRequest object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None, user=None):
    """# Retrieve StrBacenPaymentRequests
    Receive a generator of StrBacenPaymentRequest objects previously received in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "canceled"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5981626624917504", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: SLB control numbers to filter retrieved objects. Max = 100. ex: ["SLB20220101000000007"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrBacenPaymentRequest objects with updated attributes
    """
    return rest.get_stream(
        resource=_resource,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        status=status,
        ids=ids,
        end_to_end_ids=end_to_end_ids,
        user=user,
    )


def page(cursor=None, limit=None, after=None, before=None, status=None, ids=None, end_to_end_ids=None, user=None):
    """# Retrieve paged StrBacenPaymentRequests
    Receive a list of up to 100 StrBacenPaymentRequest objects previously received in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. Max = 100. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created after a specified date. ex: datetime.date(2022, 1, 1)
    - before [datetime.date or string, default None]: date filter for objects created before a specified date. ex: datetime.date(2022, 1, 2)
    - status [list of strings, default None]: filter for status of retrieved objects. Options: "created", "canceled"
    - ids [list of strings, default None]: list of ids to filter retrieved objects. Max = 100. ex: ["5981626624917504", "5718398139318272"]
    - end_to_end_ids [list of strings, default None]: SLB control numbers to filter retrieved objects. Max = 100. ex: ["SLB20220101000000007"]
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of StrBacenPaymentRequest objects with updated attributes
    - cursor to retrieve the next page of StrBacenPaymentRequest objects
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
        user=user,
    )
