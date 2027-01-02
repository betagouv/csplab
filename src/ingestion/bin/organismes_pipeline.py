#!/usr/bin/env python
import argparse
import asyncio
import logging

from application.usecases.import_organismes import ImportOrganismesCommand
from application.usecases.publish_organismes import PublishOrganismesCommand
from domain.value_objects.organisme_referentiel import OrganismeReferentiel
from infrastructure.di.container import (
    Container,
    create_container,
    import_organismes_usecase_for,
)
from infrastructure.observability.script import run_script

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 60


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Importe et publie les organismes")
    parser.add_argument(
        "--referentiel",
        type=OrganismeReferentiel,
        choices=list(OrganismeReferentiel),
        help="Référentiel à traiter (par défaut : tous les référentiels)",
    )
    return parser.parse_args()


async def _process(container: Container, referentiel: OrganismeReferentiel) -> None:
    use_case = import_organismes_usecase_for(container, referentiel)
    import_result = await use_case.execute(
        ImportOrganismesCommand(referentiel=referentiel)
    )
    if import_result.referentiel is None:
        logger.info(
            "No organismes imported for referentiel %s, skipping clean", referentiel
        )
        return

    organismes = await container.clean_raw_organismes_usecase().execute(
        import_result.referentiel
    )
    if not organismes:
        logger.info(
            "No organismes to publish for referentiel %s, skipping publish",
            import_result.referentiel,
        )
        return

    await container.publish_organismes_usecase().execute(
        PublishOrganismesCommand(organismes=organismes)
    )


async def _run(referentiel: OrganismeReferentiel | None = None) -> None:
    container: Container = create_container()

    referentiels = (
        [referentiel] if referentiel is not None else list(OrganismeReferentiel)
    )

    for current_referentiel in referentiels:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                await _process(container, current_referentiel)
                break
            except Exception:
                if attempt == MAX_ATTEMPTS:
                    raise
                logger.warning(
                    "%s failed, retrying", current_referentiel, exc_info=True
                )
                await asyncio.sleep(RETRY_DELAY_SECONDS)


def main() -> None:
    args = _parse_args()
    run_script(_run(args.referentiel))


if __name__ == "__main__":
    main()
