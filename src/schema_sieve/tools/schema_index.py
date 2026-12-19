import re


def tokenize(text):
    return [w for w in re.findall(r"[a-zA-Z0-9_]+", str(text).lower()) if len(w) > 1]


def schema_fields(tool):
    spec = tool.get("function", tool)
    name = spec.get("name", tool.get("name", ""))
    description = spec.get("description", "")
    parameters = spec.get("parameters", spec.get("input_schema", {}))
    properties = parameters.get("properties", {}) if isinstance(parameters, dict) else {}
    details = " ".join(f"{k} {v.get('description', '') if isinstance(v, dict) else ''}" for k, v in properties.items())
    return name, description, details


def index_schema(tool):
    name, description, details = schema_fields(tool)
    return {"name": tokenize(name), "description": tokenize(description), "parameters": tokenize(details)}
