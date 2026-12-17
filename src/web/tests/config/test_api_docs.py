from django.conf import settings

from config.api_docs import CSPLAB_TCHAP_URL, read_api_doc


def test_read_api_doc_replaces_the_tchap_placeholder(tmp_path):
    doc = tmp_path / "doc.md"
    doc.write_text("[Tchap]({{CSPLAB_TCHAP_URL}})")

    assert read_api_doc(doc) == f"[Tchap]({CSPLAB_TCHAP_URL})"


def test_contact_section_of_redoc_links_to_tchap():
    (contact,) = [
        tag for tag in settings.SPECTACULAR_SETTINGS["TAGS"] if tag["name"] == "contact"
    ]

    assert CSPLAB_TCHAP_URL in contact["description"]
    assert "{{" not in contact["description"]
