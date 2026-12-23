from infrastructure.django_apps.commons.enums import (
    ACTIONS_BY_EVENT_TYPE,
    AuditAction,
    AuditEventType,
)

ACTIONS_OUTSIDE_THE_HISTORIES = {
    AuditAction.CANDIDATURES_ETAPE_CHANGED,
    AuditAction.RECRUTEMENT_ETAPES_UPDATED,
    AuditAction.ORGANISME_ETAPES_UPDATED,
    AuditAction.ORGANISME_AGENTS_LISTED,
    AuditAction.OFFRE_STATUS_CHANGED,
    AuditAction.AGENT_PROFILE_CREATED,
    AuditAction.CANDIDAT_PROFILE_CREATED,
    AuditAction.API_ACCOUNT_DEACTIVATED,
    AuditAction.API_TOKENS_REVOKED,
}


def _event_types_of(action):
    return [t for t, actions in ACTIONS_BY_EVENT_TYPE.items() if action in actions]


def test_every_history_action_belongs_to_exactly_one_event_type():
    misclassified = {
        action: _event_types_of(action)
        for action in AuditAction
        if action not in ACTIONS_OUTSIDE_THE_HISTORIES
        and len(_event_types_of(action)) != 1
    }

    assert misclassified == {}


def test_actions_outside_the_histories_belong_to_no_event_type():
    classified = {
        action: _event_types_of(action)
        for action in ACTIONS_OUTSIDE_THE_HISTORIES
        if _event_types_of(action)
    }

    assert classified == {}


def test_every_event_type_has_its_actions():
    assert set(ACTIONS_BY_EVENT_TYPE) == set(AuditEventType)
