from uuid import uuid4

import factory
from factory.django import DjangoModelFactory

from infrastructure.django_apps.referentiel.models.emploi_reference import (
    EmploiReferenceModel,
)


class EmploiReferenceDjangoFactory(DjangoModelFactory):
    class Meta:
        model = EmploiReferenceModel

    id = factory.LazyFunction(uuid4)
    code = factory.Sequence(lambda n: f"ERFAM{n:03d}")
    label = factory.Faker("job", locale="fr_FR")
    functional_area_code = "FAM"
    archived_at = None
