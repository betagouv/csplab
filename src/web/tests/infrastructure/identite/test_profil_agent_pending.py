import pytest

from infrastructure.factories.identite.agent_django_factory import AgentDjangoFactory


@pytest.mark.parametrize(
    ("first_name", "last_name", "pending"),
    [
        ("", "", True),
        ("Camille", "", False),
        ("", "Durand", False),
        ("Camille", "Durand", False),
    ],
)
def test_an_agent_is_pending_until_their_identity_is_known(
    first_name, last_name, pending
):
    agent = AgentDjangoFactory.build(
        utilisateur__first_name=first_name, utilisateur__last_name=last_name
    )

    assert agent.pending is pending
