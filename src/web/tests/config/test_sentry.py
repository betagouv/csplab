from config.settings._sentry import strip_sentry_sensitive_data


def test_scrubs_nested_keys_in_request_body():
    event = {
        "request": {
            "data": {
                "candidat": {"email": "jean@example.org", "nom": "Dupont"},
                "pieces": [{"token": "abc", "type": "cv"}],
            }
        }
    }

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["data"] == {
        "candidat": {"email": "[Filtered]", "nom": "Dupont"},
        "pieces": [{"token": "[Filtered]", "type": "cv"}],
    }


def test_scrubs_sensitive_keys_in_query_string():
    event = {"request": {"query_string": "Email=jean%40example.org&page=2&q="}}

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["query_string"] == "Email=%5BFiltered%5D&page=2&q="


def test_scrubs_sensitive_request_headers():
    event = {
        "request": {"headers": {"Authorization": "Bearer abc", "Accept": "text/html"}}
    }

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["headers"] == {
        "Authorization": "[Filtered]",
        "Accept": "text/html",
    }


def test_leaves_non_dict_body_untouched():
    event = {"request": {"data": "raw"}}

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["data"] == "raw"
