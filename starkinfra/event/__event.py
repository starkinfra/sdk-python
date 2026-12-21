from ..utils import rest
from ..utils.parse import parse_and_verify
from starkcore.utils.api import from_api_json
from starkcore.utils.resource import Resource
from starkcore.utils.checks import check_datetime, check_date
from ..creditnote.log.__log import _resource as _creditnote_log_resource
from ..pixkey.log.__log import _resource as _pixkey_log_resource
from ..pixclaim.log.__log import _resource as _pixclaim_log_resource
from ..pixrequest.log.__log import _resource as _pixrequest_log_resource
from ..pixreversal.log.__log import _resource as _pixreversal_log_resource
from ..pixchargeback.log.__log import _resource as _pixchargeback_log_resource
from ..pixdispute.log.__log import _resource as _pixdispute_log_resource
from ..pixinfraction.log.__log import _resource as _pixinfraction_log_resource
from ..pixpullsubscription.log.__log import _resource as _pixpullsubscription_log_resource
from ..pixpullrequest.log.__log import _resource as _pixpullrequest_log_resource
from ..issuingcard.log.__log import _resource as _issuingcard_log_resource
from ..issuinginvoice.log.__log import _resource as _issuinginvoice_log_resource
from ..issuingpurchase.log.__log import _resource as _issuingpurchase_log_resource
from ..businessidentity.log.__log import _resource as _businessidentity_log_resource
from ..strtedrequest.log.__log import _resource as _strtedrequest_log_resource
from ..strtedreversal.log.__log import _resource as _strtedreversal_log_resource
from ..strinternalrequest.log.__log import _resource as _strinternalrequest_log_resource
from ..strexternalrequest.log.__log import _resource as _strexternalrequest_log_resource
from ..strinstitutionrequest.log.__log import _resource as _strinstitutionrequest_log_resource
from ..strinstitutionreversal.log.__log import _resource as _strinstitutionreversal_log_resource
from ..strjudicialrequest.log.__log import _resource as _strjudicialrequest_log_resource
from ..strbacenpayment.log.__log import _resource as _strbacenpayment_log_resource
from ..strbacenpaymentrequest.log.__log import _resource as _strbacenpaymentrequest_log_resource
from ..strinternalrequestscheduler.log.__log import _resource as _strinternalrequestscheduler_log_resource
from ..bacenuserpermissionholmes.log.__log import _resource as _bacenuserpermissionholmes_log_resource


_resource_by_subscription = {
    "pix-key": _pixkey_log_resource,
    "pix-claim": _pixclaim_log_resource,
    "pix-chargeback": _pixchargeback_log_resource,
    "pix-dispute": _pixdispute_log_resource,
    "pix-infraction": _pixinfraction_log_resource,
    "pix-request.in": _pixrequest_log_resource,
    "pix-request.out": _pixrequest_log_resource,
    "pix-reversal.in": _pixreversal_log_resource,
    "pix-reversal.out": _pixreversal_log_resource,
    "pix-pull-subscription": _pixpullsubscription_log_resource,
    "pix-pull-request": _pixpullrequest_log_resource,
    "issuing-card": _issuingcard_log_resource,
    "issuing-invoice": _issuinginvoice_log_resource,
    "issuing-purchase": _issuingpurchase_log_resource,
    "credit-note": _creditnote_log_resource,
    "business-identity": _businessidentity_log_resource,
    "str-ted-request.in": _strtedrequest_log_resource,
    "str-ted-request.out": _strtedrequest_log_resource,
    "str-ted-reversal.in": _strtedreversal_log_resource,
    "str-ted-reversal.out": _strtedreversal_log_resource,
    "str-external-request.in": _strexternalrequest_log_resource,
    "str-external-request.out": _strexternalrequest_log_resource,
    "str-institution-request.in": _strinstitutionrequest_log_resource,
    "str-institution-request.out": _strinstitutionrequest_log_resource,
    "str-institution-reversal.in": _strinstitutionreversal_log_resource,
    "str-institution-reversal.out": _strinstitutionreversal_log_resource,
    "str-internal-request.in": _strinternalrequest_log_resource,
    "str-internal-request.out": _strinternalrequest_log_resource,
    "str-judicial-request.out": _strjudicialrequest_log_resource,
    "str-bacen-payment": _strbacenpayment_log_resource,
    "str-bacen-payment-request": _strbacenpaymentrequest_log_resource,
    "str-internal-request-scheduler": _strinternalrequestscheduler_log_resource,
    "bacen-user-permission-holmes": _bacenuserpermissionholmes_log_resource,
}


class Event(Resource):
    """# Webhook Event object
    An Event is the notification received from the subscription to the Webhook.
    Events cannot be created, but may be retrieved from the Stark Infra API to
    list all generated updates on entities.
    ## Attributes (return-only):
    - id [string]: unique id returned when the Event is created. ex: "5656565656565656"
    - log [Log]: a Log object from one of the subscribed services (PixRequestLog, PixReversalLog, StrTedRequestLog, StrTedReversalLog). Subscriptions without a Log class keep a raw dict
    - created [datetime.datetime]: creation datetime for the notification Event. ex: datetime.datetime(2020, 3, 10, 10, 30, 0, 0)
    - is_delivered [bool]: true if the Event has been successfully delivered to the user url. ex: False
    - subscription [string]: service that triggered this Event. Options: "pix-request.in", "pix-request.out", "pix-reversal.in", "pix-reversal.out", "pix-key", "pix-claim", "pix-infraction", "pix-chargeback", "pix-dispute", "pix-pull-subscription", "pix-pull-request", "issuing-card", "issuing-invoice", "issuing-purchase", "credit-note", "business-identity", "str-ted-request.in", "str-ted-request.out", "str-ted-reversal.in", "str-ted-reversal.out", "str-external-request.in", "str-external-request.out", "str-institution-request.in", "str-institution-request.out", "str-institution-reversal.in", "str-institution-reversal.out", "str-internal-request.in", "str-internal-request.out", "str-judicial-request.out", "str-bacen-payment", "str-bacen-payment-request", "str-notification", "str-internal-request-scheduler", "bacen-user-permission-holmes". The "str-notification" subscription and any STR subscription without a Log class keep the log as a raw dict
    - workspace_id [string]: ID of the Workspace that generated this Event. Mostly used when multiple Workspaces have Webhooks registered to the same endpoint. ex: "4545454545454545"
    """

    def __init__(self, log, created, is_delivered, subscription, workspace_id, id):
        Resource.__init__(self, id=id)

        self.log = log
        self.created = check_datetime(created)
        self.is_delivered = is_delivered
        self.subscription = subscription
        self.workspace_id = workspace_id
        if subscription in _resource_by_subscription:
            self.log = from_api_json(resource=_resource_by_subscription[subscription], json=log)


_resource = {"class": Event, "name": "Event"}


def get(id, user=None):
    """# Retrieve a specific notification Event
    Receive a single notification Event object previously created in the Stark Infra API by its id
    ## Parameters (required):
    - id [string]: object unique id. ex: "5656565656565656"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - Event object with updated attributes
    """
    return rest.get_id(resource=_resource, id=id, user=user)


def query(limit=None, after=None, before=None, is_delivered=None, user=None):
    """# Retrieve notification Events
    Receive a generator of notification Event objects previously created in the Stark Infra API
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of objects to be retrieved. Unlimited if None. ex: 35
    - after [datetime.date or string, default None]: date filter for objects created only after specified date. ex: datetime.date(2020, 3, 10)
    - before [datetime.date or string, default None]: date filter for objects created only before specified date. ex: datetime.date(2020, 3, 10)
    - is_delivered [bool, default None]: bool to filter successfully delivered events. ex: True or False
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of Event objects with updated attributes
    """
    return rest.get_stream(
        resource=_resource,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        is_delivered=is_delivered,
        user=user,
    )


def page(cursor=None, limit=None, after=None, before=None, is_delivered=None, user=None):
    """# Retrieve paged Events
    Receive a list of up to 100 Event objects previously created in the Stark Infra API and the cursor to the next page.
    Use this function instead of query if you want to manually page your requests.
    ## Parameters (optional):
    - cursor [string, default None]: cursor returned on the previous page function call
    - limit [integer, default 100]: maximum number of objects to be retrieved. It must be an integer between 1 and 100. ex: 50
    - after [datetime.date or string, default None]: date filter for objects created only after specified date. ex: datetime.date(2020, 3, 10)
    - before [datetime.date or string, default None]: date filter for objects created only before specified date. ex: datetime.date(2020, 3, 10)
    - is_delivered [bool, default None]: bool to filter successfully delivered events. ex: True or False
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - list of Event objects with updated attributes
    - cursor to retrieve the next page of Event objects
    """
    return rest.get_page(
        resource=_resource,
        cursor=cursor,
        limit=limit,
        after=check_date(after),
        before=check_date(before),
        is_delivered=is_delivered,
        user=user,
    )


def delete(id, user=None):
    """# Delete a Webhook Event entity
    Delete a notification Event entity previously created in the Stark Infra API by its ID
    ## Parameters (required):
    - id [string]: Event unique id. ex: "5656565656565656"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - deleted Event object
    """
    return rest.delete_id(resource=_resource, id=id, user=user)


def update(id, is_delivered, user=None):
    """# Update notification Event entity
    Update notification Event by passing id.
    If is_delivered is True, the event will no longer be returned on queries with is_delivered=False.
    ## Parameters (required):
    - id [string]: Event unique id. ex: "5656565656565656"
    - is_delivered [bool]: If True and event hasn't been delivered already, event will be set as delivered. ex: True
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - target Event with updated attributes
    """
    payload = {
        "is_delivered": is_delivered
    }
    return rest.patch_id(resource=_resource, id=id, user=user, payload=payload)


def parse(content, signature, user=None):
    """# Create a single notification Event from a content string
    Create a single Event object received from Event listening at subscribed user endpoint.
    If the provided digital signature does not check out with the StarkInfra public key, a
    starkinfra.error.InvalidSignatureError will be raised.
    ## Parameters (required):
    - content [string]: response content from request received at user endpoint (not parsed)
    - signature [string]: base-64 digital signature received at response header "digital-signature"
    ## Parameters (optional):
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - Parsed Event object
    """

    return parse_and_verify(
        content=content,
        signature=signature,
        user=user,
        resource=_resource,
        key="event",
    )
