from pathlib import Path

CSPLAB_TCHAP_URL = (
    "https://tchap.gouv.fr/#/room/!qhvvUVvMxxOUAAMqzi:agent.dinum.tchap.gouv.fr"
)
CSPLAB_TICKET_FORM_URL = (
    "https://grist.numerique.gouv.fr/o/csplab/forms/cDzzg3ygAyX6rvPsCtaVqa/257"
)

_PLACEHOLDERS = {
    "{{CSPLAB_TCHAP_URL}}": CSPLAB_TCHAP_URL,
    "{{CSPLAB_TICKET_FORM_URL}}": CSPLAB_TICKET_FORM_URL,
}


def read_api_doc(path: Path) -> str:
    doc = path.read_text()
    for placeholder, url in _PLACEHOLDERS.items():
        doc = doc.replace(placeholder, url)
    return doc
