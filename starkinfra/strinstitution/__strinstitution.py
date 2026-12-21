from ..utils import rest
from starkcore.utils.subresource import SubResource


class StrInstitution(SubResource):
    """# StrInstitution object
    The StrInstitution list holds every institution registered as an STR participant at the BCB.
    The list is refreshed by an internal worker, so results are eventually consistent with the BCB.
    ## Attributes (return-only):
    - code [string]: bank code (COMPE) of the institution, without leading zeros. Empty when the institution has none. ex: "341"
    - ispb [string]: ISPB code of the institution. ex: "60701190"
    - name [string]: short name of the institution. ex: "ITAÚ UNIBANCO S.A."
    - full_name [string]: full name of the institution. ex: "ITAÚ UNIBANCO S.A."
    """

    def __init__(self, code=None, ispb=None, name=None, full_name=None):
        self.code = code
        self.ispb = ispb
        self.name = name
        self.full_name = full_name


_resource = {"class": StrInstitution, "name": "StrInstitution"}


def query(limit=None, codes=None, ispbs=None, search=None, user=None):
    """# Retrieve StrInstitutions
    Receive a generator of StrInstitution objects, the institutions registered as STR participants at the BCB.
    This route is not paginated: one call returns the matching institutions up to limit. Without limit, the API's default applies, so pass limit (up to 10000) to get the whole list.
    ## Parameters (optional):
    - limit [integer, default None]: maximum number of results in the single request. Max = 10000. ex: 5000
    - codes [list of strings, default None]: bank codes (COMPE) to filter by. ex: ["341", "237"]
    - ispbs [list of strings, default None]: ISPB codes to filter by. ex: ["60701190"]
    - search [string, default None]: terms that the name, full name, code or ISPB must all match. ex: "itau"
    - user [Organization/Project object, default None]: Organization or Project object. Not necessary if starkinfra.user was set before function call.
    ## Return:
    - generator of StrInstitution objects with updated attributes
    """
    # get_stream would cap limit at 100 and, without a cursor, return no more than that
    institutions, _ = rest.get_page(
        resource=_resource,
        limit=limit,
        codes=codes,
        ispbs=ispbs,
        search=search,
        user=user,
    )
    for institution in institutions:
        yield institution
