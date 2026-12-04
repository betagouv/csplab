from datetime import UTC, datetime

import pytest

from application.ingestion.services.offres_par_source import list_source_offers
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.ingestion.source_django_factory import (
    SourceDjangoFactory,
)
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)


@pytest.mark.parametrize("caller", ["api_key", "superuser"])
def test_lists_the_active_offers_of_the_source(db, caller):
    source = SourceDjangoFactory()
    offer = OfferDjangoFactory(source=source)
    OfferDjangoFactory(source=source, archived_at=datetime.now(UTC))
    OfferDjangoFactory()
    user = None if caller == "api_key" else UtilisateurDjangoFactory(is_superuser=True)

    assert list(list_source_offers(source.source_id, user)) == [offer]


def test_reads_the_siret_of_the_talentsoft_organisme(db):
    organisme = OrganismeDjangoFactory()
    offer = OfferDjangoFactory(
        talentsoft_organisme_entity_code=TalentsoftOrganismeDjangoFactory(
            organisme=organisme
        )
    )

    (listed,) = list_source_offers(offer.source_id, None)

    assert listed.organisation_siret == organisme.siret
