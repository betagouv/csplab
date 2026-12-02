import asyncio

from config.app_config import AppConfig
from config.logger_names import LoggerName
from infrastructure.external_gateways.dtos.ingres_emplois_reference_dtos import (
    IngresEmploiReference,
)
from infrastructure.external_gateways.piste_client import PisteClient
from infrastructure.gateways.shared.logger import LoggerService

EMPLOIS_REFERENCE_NOMENCLATURE = "RMFP_EMPL_REF_CSP"


def fetch_emplois_reference() -> list[IngresEmploiReference]:
    piste_client = PisteClient(
        config=AppConfig.from_django_settings().piste,
        logger_service=LoggerService(LoggerName.INGESTION.value),
    )
    return asyncio.run(_fetch_emplois_reference(piste_client))


async def _fetch_emplois_reference(
    piste_client: PisteClient,
) -> list[IngresEmploiReference]:
    async with piste_client:
        response = await piste_client.get(
            EMPLOIS_REFERENCE_NOMENCLATURE, params={"enVigueur": "true", "full": "true"}
        )
    items = response.json()["items"]
    return [IngresEmploiReference.model_validate(item) for item in items]
