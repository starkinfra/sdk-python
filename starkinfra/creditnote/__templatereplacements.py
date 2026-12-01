from starkcore.utils.subresource import SubResource


class TemplateReplacements(SubResource):
    """# creditnote.TemplateReplacements object
    The creditnote.TemplateReplacements object carries the custom values used to fill the placeholders
    of the contract template of a CreditNote. Its attributes are free: they depend on the template.
    ## Parameters (optional):
    - **kwargs [string]: placeholder name and its value. A name with underscores is converted to camelCase when sent
        (guarantor_name is sent as guarantorName), a name already in camelCase is sent as written, and values that
        are None are not sent. Two names that reach the same placeholder (nome_avalista and nomeAvalista) keep only one.
        Names starting with an underscore are not allowed. ex: guarantor_name="Jon Snow"
    One dict may also be passed as the only positional argument, and the keyword arguments win over its keys.
    """

    def __init__(*args, **kwargs):
        self = args[0]
        values = dict(_positional_values(args[1:]))
        values.update(kwargs)
        for key, value in values.items():
            if key.startswith("_"):
                raise ValueError("template replacement names cannot start with an underscore: {key}".format(key=key))
            setattr(self, key, value)


def _positional_values(args):
    if len(args) == 0:
        return {}
    if len(args) > 1 or not isinstance(args[0], dict):
        raise TypeError("TemplateReplacements takes at most one positional dict, plus keyword arguments, got: {types}".format(
            types=", ".join(type(arg).__name__ for arg in args)
        ))
    return args[0]
