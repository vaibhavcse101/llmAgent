import inspect

TYPE_MAP = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    list: "array",
    dict: "object",
}


def function_to_schema(func):
    """Describe a Python function in the JSON shape a model expects for a tool."""
    properties = {}
    required = []

    for p in inspect.signature(func).parameters.values():
        # every parameter is described; unknown or missing type hints become "string"
        properties[p.name] = {"type": TYPE_MAP.get(p.annotation, "string")}
        # only parameters without a default are required
        if p.default is inspect.Parameter.empty:
            required.append(p.name)

    return {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": inspect.getdoc(func) or "",
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }
