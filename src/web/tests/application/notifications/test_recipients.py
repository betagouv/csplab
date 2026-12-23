import pytest

from application.notifications.services.deliver_email import is_recipient_allowed


@pytest.mark.parametrize(
    ("recipient", "allowed_domains", "expected"),
    [
        ("agent@example.com", ["example.com"], True),
        ("Agent@Example.COM", ["example.com"], True),
        ("agent@interieur.example.com", ["example.com"], False),
        ("agent@interieur.example.com", ["*.example.com"], True),
        ("agent@gouv.fr.example.com", ["*.gouv.fr"], False),
        ("agent@beta.gouv.fr.example.com", ["beta.gouv.fr"], False),
        ("agent@example.com", ["*"], True),
        ("agent@example.com", [], False),
    ],
)
def test_is_recipient_allowed(recipient, allowed_domains, expected):
    assert is_recipient_allowed(recipient, allowed_domains) is expected
