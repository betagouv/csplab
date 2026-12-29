PUBLIC_PATH = "/api"

_RATE_LIMIT_HEADERS = {
    "X-RateLimit-Limit": {
        "schema": {"type": "integer"},
        "description": "Nombre maximal d'appels autorisés sur la fenêtre courante.",
    },
    "X-RateLimit-Remaining": {
        "schema": {"type": "integer"},
        "description": "Nombre d'appels restants sur la fenêtre courante.",
    },
    "X-RateLimit-Reset": {
        "schema": {"type": "integer"},
        "description": (
            "Timestamp Unix (secondes) auquel la fenêtre courante se réinitialise."
        ),
    },
}

_RETRY_AFTER_HEADER = {
    "schema": {"type": "integer"},
    "description": "Nombre de secondes à attendre avant de pouvoir réessayer.",
}


def _header_ref(name):
    return {"$ref": f"#/components/headers/{name}"}


_RATE_LIMIT_HEADER_REFS = {name: _header_ref(name) for name in _RATE_LIMIT_HEADERS}


def postprocess_add_rate_limit_headers(result, **kwargs):
    components_headers = result.setdefault("components", {}).setdefault("headers", {})
    for name, spec in _RATE_LIMIT_HEADERS.items():
        components_headers.setdefault(name, dict(spec))

    responses = [
        *result["components"].get("responses", {}).values(),
        *(
            response
            for path in result.get("paths", {}).values()
            for operation in path.values()
            for response in operation.get("responses", {}).values()
            if "$ref" not in response
        ),
    ]
    for response in responses:
        headers = response.setdefault("headers", {})
        for name, ref in _RATE_LIMIT_HEADER_REFS.items():
            headers.setdefault(name, dict(ref))
    return result


_TOO_MANY_REQUESTS_RESPONSE = {
    "description": "Nombre maximal d'appels autorisés dépassé.",
    "content": {
        "application/json": {
            "schema": {
                "type": "object",
                "properties": {
                    "detail": {
                        "type": "string",
                        "example": (
                            "Request was throttled. Expected available in 42 seconds."
                        ),
                    },
                },
            },
        },
    },
    "headers": {
        "Retry-After": _header_ref("Retry-After"),
        **_RATE_LIMIT_HEADER_REFS,
    },
}


def postprocess_add_too_many_requests_response(result, **kwargs):
    components_headers = result.setdefault("components", {}).setdefault("headers", {})
    components_headers.setdefault("Retry-After", dict(_RETRY_AFTER_HEADER))

    for path in result.get("paths", {}).values():
        for operation in path.values():
            responses = operation.get("responses")
            if responses is None:
                continue
            responses.setdefault("429", dict(_TOO_MANY_REQUESTS_RESPONSE))
    return result


_CSPLAB_ONLY_BADGE = {"name": "Réservé à CSPLab", "color": "#b34000"}


def postprocess_add_csplab_only_badge(result, **kwargs):
    for path in result.get("paths", {}).values():
        for operation in path.values():
            if operation.get("security") == [{"ApiKeyAuth": []}]:
                operation["x-badges"] = [dict(_CSPLAB_ONLY_BADGE)]
    return result


def preprocess_public_only(endpoints, **kwargs):
    selected_endpoints = []
    for path, path_regex, method, callback in endpoints:
        if path.startswith(PUBLIC_PATH):
            selected_endpoints.append((path, path_regex, method, callback))
    return selected_endpoints


def preprocess_internal_only(endpoints, **kwargs):
    selected_endpoints = []
    for path, path_regex, method, callback in endpoints:
        if not path.startswith(PUBLIC_PATH):
            selected_endpoints.append((path, path_regex, method, callback))
    return selected_endpoints
