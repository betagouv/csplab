from datetime import timedelta
from itertools import product
from unittest.mock import Mock

import pytest
from django.utils import timezone

from application.recruteur.services.change_offre_status import change_offre_status
from domain.recruteur.errors.offre_errors import (
    OffreEndDateRefused,
    OffreOutsidePublicationWindow,
    OffreTransitionRefused,
    OffreUnpublicationReasonMismatch,
)
from infrastructure.django_apps.commons.enums import AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.referentiel.models.offer import (
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

pytestmark = pytest.mark.django_db

ALLOWED = {
    (OfferStatus.DRAFT, OfferStatus.PUBLISHED),
    (OfferStatus.PUBLISHED, OfferStatus.UNPUBLISHED),
    (OfferStatus.PUBLISHED, OfferStatus.ARCHIVED),
    (OfferStatus.UNPUBLISHED, OfferStatus.PUBLISHED),
    (OfferStatus.UNPUBLISHED, OfferStatus.ARCHIVED),
}


def _in(days):
    return timezone.now() + timedelta(days=days)


def _offre(status, **fields):
    return OfferDjangoFactory(
        status=status,
        archived_at=_in(-1) if status == OfferStatus.ARCHIVED else None,
        unpublication_reason=_reason(status),
        **{"end_publication_date": _in(30), **fields},
    )


def _reason(status):
    return UnpublicationReason.PAUSED if status == OfferStatus.UNPUBLISHED else None


def _change(offre, status, **kwargs):
    change_offre_status(
        offre_id=offre.id,
        status=status,
        utilisateur=UtilisateurDjangoFactory(),
        **{"unpublication_reason": _reason(status), **kwargs},
    )
    offre.refresh_from_db()


@pytest.mark.parametrize(("old_status", "status"), sorted(ALLOWED))
def test_allowed_transition_is_saved_and_logged(old_status, status):
    offre = _offre(old_status, status_changed_at=_in(-1))
    before = timezone.now()

    _change(offre, status)

    assert offre.status == status
    assert offre.status_changed_at >= before
    assert offre.unpublication_reason == _reason(status)
    assert (offre.archived_at is not None) is (status == OfferStatus.ARCHIVED)
    log = AuditLogModel.objects.get(object_type=ObjectType.OFFRE, object_id=offre.id)
    assert log.action == AuditAction.OFFRE_STATUS_CHANGED
    assert log.details["statut"] == status
    assert log.details["ancien_statut"] == old_status
    assert log.details.get("motif_depublication") == _reason(status)


@pytest.mark.parametrize(
    ("old_status", "status"), sorted(set(product(OfferStatus, OfferStatus)) - ALLOWED)
)
def test_other_transitions_are_refused(old_status, status):
    offre = _offre(old_status)

    with pytest.raises(OffreTransitionRefused):
        _change(offre, status)

    offre.refresh_from_db()
    assert offre.status == old_status
    assert not AuditLogModel.objects.exists()


@pytest.mark.parametrize(
    "dates",
    [{"end_publication_date": _in(-2)}, {"publication_date": _in(2)}],
)
def test_republication_outside_the_window_is_refused(dates):
    offre = _offre(OfferStatus.UNPUBLISHED, **dates)

    with pytest.raises(OffreOutsidePublicationWindow):
        _change(offre, OfferStatus.PUBLISHED)


def test_republication_without_end_date_is_allowed():
    offre = _offre(OfferStatus.UNPUBLISHED, end_publication_date=None)

    _change(offre, OfferStatus.PUBLISHED)

    assert offre.status == OfferStatus.PUBLISHED


def test_ended_offre_is_republished_with_a_new_end_date():
    offre = _offre(OfferStatus.UNPUBLISHED, end_publication_date=_in(-2))
    new_end = _in(30)

    _change(offre, OfferStatus.PUBLISHED, end_publication_date=new_end)

    assert offre.status == OfferStatus.PUBLISHED
    assert offre.end_publication_date == new_end


@pytest.mark.parametrize(
    ("old_status", "status", "reason"),
    [
        (OfferStatus.PUBLISHED, OfferStatus.UNPUBLISHED, None),
        (OfferStatus.PUBLISHED, OfferStatus.ARCHIVED, UnpublicationReason.PAUSED),
        (OfferStatus.UNPUBLISHED, OfferStatus.PUBLISHED, UnpublicationReason.PAUSED),
    ],
)
def test_reason_is_required_only_to_unpublish(old_status, status, reason):
    offre = _offre(old_status)

    with pytest.raises(OffreUnpublicationReasonMismatch):
        _change(offre, status, unpublication_reason=reason)


@pytest.mark.parametrize("status", [OfferStatus.UNPUBLISHED, OfferStatus.ARCHIVED])
def test_end_date_is_refused_unless_publishing(status):
    offre = _offre(OfferStatus.PUBLISHED)

    with pytest.raises(OffreEndDateRefused):
        _change(offre, status, end_publication_date=_in(60))


def test_status_is_unchanged_when_logging_fails(monkeypatch):
    offre = _offre(OfferStatus.PUBLISHED)
    monkeypatch.setattr(
        "application.recruteur.services.change_offre_status.log_action",
        Mock(side_effect=RuntimeError),
    )

    with pytest.raises(RuntimeError):
        _change(offre, OfferStatus.ARCHIVED)

    offre.refresh_from_db()
    assert offre.status == OfferStatus.PUBLISHED
