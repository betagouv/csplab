from django.conf import settings

from config.api_docs import CSPLAB_TCHAP_URL, CSPLAB_TICKET_FORM_URL, read_api_doc


def test_read_api_doc_replaces_the_placeholders(tmp_path):
    doc = tmp_path / "doc.md"
    doc.write_text("[Tchap]({{CSPLAB_TCHAP_URL}}) [Ticket]({{CSPLAB_TICKET_FORM_URL}})")

    assert read_api_doc(doc) == (
        f"[Tchap]({CSPLAB_TCHAP_URL}) [Ticket]({CSPLAB_TICKET_FORM_URL})"
    )


def test_contact_section_of_redoc_links_to_tchap_and_ticket_form():
    (contact,) = [
        tag for tag in settings.SPECTACULAR_SETTINGS["TAGS"] if tag["name"] == "contact"
    ]

    assert CSPLAB_TCHAP_URL in contact["description"]
    assert CSPLAB_TICKET_FORM_URL in contact["description"]
    assert "{{" not in contact["description"]


def test_authentication_section_of_redoc_describes_token_flow_and_rate_limits():
    (token,) = [
        tag for tag in settings.SPECTACULAR_SETTINGS["TAGS"] if tag["name"] == "token"
    ]

    assert "#tag/token/operation/token_create" in token["description"]
    assert "#tag/token/operation/token_refresh_create" in token["description"]
    assert "Retry-After" in token["description"]
