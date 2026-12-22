import pytest

from application.notifications.services.deliver_email import is_recipient_allowed


@pytest.mark.parametrize(
    ("recipient", "allowed_domains", "expected"),
    [
        ("agent@beta.gouv.fr", ["beta.gouv.fr"], True),
        ("Agent@Beta.Gouv.FR", ["beta.gouv.fr"], True),
        ("agent@interieur.gouv.fr", ["beta.gouv.fr"], False),
        ("agent@interieur.gouv.fr", ["*.gouv.fr"], True),
        ("agent@gouv.fr.example.com", ["*.gouv.fr"], False),
        ("agent@beta.gouv.fr.example.com", ["beta.gouv.fr"], False),
        ("agent@example.com", ["*"], True),
        ("agent@beta.gouv.fr", [], False),
    ],
)
def test_is_recipient_allowed(recipient, allowed_domains, expected):
    assert is_recipient_allowed(recipient, allowed_domains) is expected
