from pathlib import Path

CSPLAB_TCHAP_URL = (
    "https://tchap.gouv.fr/#/room/!qhvvUVvMxxOUAAMqzi:agent.dinum.tchap.gouv.fr"
)


def read_api_doc(path: Path) -> str:
    return path.read_text().replace("{{CSPLAB_TCHAP_URL}}", CSPLAB_TCHAP_URL)
