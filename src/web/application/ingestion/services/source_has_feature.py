from uuid import UUID

from infrastructure.django_apps.ingestion.models.source import (
    SourceFeature,
    SourceModel,
)


def source_has_feature(source_id: UUID, feature: SourceFeature) -> bool:
    return SourceModel.objects.filter(
        source_id=source_id, features__contains=[feature]
    ).exists()
