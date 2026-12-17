import asyncio
import logging
from datetime import date, timedelta

from huey import crontab
from huey.contrib.djhuey import HUEY, db_periodic_task, db_task, lock_task

from application.commons.services.calculate_daily_stats import (
    calculate_daily_stats as calculate_daily_stats_service,
)
from application.ingestion.interfaces.load_documents_input import LoadDocumentsInput
from application.ingestion.interfaces.load_operation_type import LoadOperationType
from application.ingestion.services.import_emplois_reference import (
    import_emplois_reference,
)
from config.logger_names import LoggerName
from domain.ingestion.entities.document import DocumentType
from infrastructure.di.ingestion.ingestion_factory import create_ingestion_container
from infrastructure.di.shared.shared_container import SharedContainer
from infrastructure.exceptions.exceptions import TaskError

API_LOG_MIN_RETENTION_DAYS = 90
INGESTION_TASK_RETRIES = 3
INGESTION_TASK_RETRY_DELAY_SECONDS = 10 * 60


@db_periodic_task(crontab(day="1", hour="5", minute="0"))
def ingest_corps():
    enqueue_ingestion_from_api(DocumentType.CORPS)


@db_periodic_task(crontab(day="1", hour="5", minute="0"))
def ingest_metiers():
    enqueue_ingestion_from_api(DocumentType.METIERS)


def enqueue_ingestion_from_api(document_type: DocumentType):
    pipeline = load_documents.s(
        {"document_type": document_type},
        usecase_name="load_documents_usecase",
    ).then(clean_documents, document_type)
    if document_type == DocumentType.METIERS:
        pipeline.then(ingest_emplois_reference)
    HUEY.enqueue(pipeline.then(vectorize_documents, document_type))


@db_periodic_task(crontab(hour="6", minute="0"))
def ingest_concours():
    HUEY.enqueue(
        clean_documents.s(DocumentType.CONCOURS).then(
            vectorize_documents, DocumentType.CONCOURS
        )
    )


@db_periodic_task(crontab(minute="*/10"))
def vectorize_offers():
    vectorize_documents(DocumentType.OFFERS)


@db_task()
def vectorize_documents(document_type: DocumentType):
    container = create_ingestion_container()
    logger = container.logger_service()
    usecase = container.vectorize_documents_usecase()

    try:
        result = usecase.execute(document_type)
        logger.info(
            "✅ Vectorization completed: %d/%d documents of type %s vectorized",
            result["vectorized"],
            result["processed"],
            document_type,
        )

        if result["errors"] > 0:
            logger.warning("⚠️ %d errors occurred", result["errors"])

        if result.get("error_details"):
            for error in result["error_details"]:
                logger.warning(
                    "%s - %s: %s",
                    error["source_type"],
                    error["source_id"],
                    error["error"],
                )
    except Exception as e:
        raise TaskError(
            message=f"Failed to vectorize documents {document_type}",
            details={"error": str(e)},
        ) from e


@db_task(retries=INGESTION_TASK_RETRIES, retry_delay=INGESTION_TASK_RETRY_DELAY_SECONDS)
def clean_documents(document_type: DocumentType):
    with lock_task(f"clean-documents-{document_type.value}"):
        _clean_documents(document_type)


def _clean_documents(document_type: DocumentType):
    container = create_ingestion_container()
    logger = container.logger_service()
    usecase = container.clean_documents_usecase()

    try:
        result = usecase.execute(document_type)
        logger.info(
            "✅ Clean completed: %d/%d documents of type %s cleaned",
            result["cleaned"],
            result["processed"],
            document_type,
        )

        if result["errors"] > 0:
            logger.warning("⚠️ %d errors occurred", result["errors"])

        if result.get("error_details"):
            for error in result["error_details"]:
                logger.warning(
                    "Entity %s: %s",
                    error["entity_id"],
                    error["error"],
                )
    except Exception as e:
        raise TaskError(
            message=f"Failed to clean documents {document_type}",
            details={"error": str(e)},
        ) from e


@db_task(retries=INGESTION_TASK_RETRIES, retry_delay=INGESTION_TASK_RETRY_DELAY_SECONDS)
@lock_task("ingest-emplois-reference")
def ingest_emplois_reference():
    result = import_emplois_reference()
    logging.getLogger(LoggerName.INGESTION.value).info(
        "✅ Emplois de référence imported: %d created, %d updated, %d archived, "
        "%d metiers without emploi de référence",
        result.created,
        result.updated,
        result.archived,
        result.unlinked_metiers,
    )


@db_task(retries=INGESTION_TASK_RETRIES, retry_delay=INGESTION_TASK_RETRY_DELAY_SECONDS)
def load_documents(kwargs, usecase_name):
    container = create_ingestion_container()
    logger = container.logger_service()
    usecase = getattr(container, usecase_name)()
    input_data = LoadDocumentsInput(
        operation_type=LoadOperationType.FETCH_FROM_API, kwargs=kwargs
    )
    try:
        result = asyncio.run(usecase.execute(input_data))
        logger.info(
            "✅ Load completed: %d created, %d updated",
            result["created"],
            result["updated"],
        )
        if result["errors"]:
            logger.warning("⚠️ %d errors occurred", len(result["errors"]))

    except Exception as e:
        raise TaskError(
            message=f"Failed to load documents type {kwargs['document_type']}",
            details={"error": str(e)},
        ) from e


@db_periodic_task(crontab(hour="3", minute="0"))
@lock_task("aggregate-api-logs-periodic")
def aggregate_api_logs_periodic():
    aggregate_api_logs(target_date=date.today() - timedelta(days=1))


@db_task()
def aggregate_api_logs(target_date: date):
    logger = logging.getLogger(LoggerName.INGESTION.value)
    logger.info("Aggregating API logs for %s…", target_date)

    container = SharedContainer()
    api_log_repository = container.api_log_repository()
    aggregation_repository = container.api_log_daily_aggregation_repository()

    aggregations = api_log_repository.get_counts_by_date(target_date)

    if not aggregations:
        logger.info("No API logs found for %s, skipping.", target_date)
        return

    aggregation_repository.insert_for_date(target_date, aggregations)
    logger.info("Inserted %d aggregation rows for %s.", len(aggregations), target_date)


@db_periodic_task(crontab(hour="4", minute="0"))
@lock_task("purge-api-logs-periodic")
def purge_api_logs_periodic():
    purge_api_logs()


@db_task()
def purge_api_logs(retention_days: int = API_LOG_MIN_RETENTION_DAYS):
    logger = logging.getLogger(LoggerName.INGESTION.value)

    container = SharedContainer()
    api_log_repository = container.api_log_repository()
    cutoff = date.today() - timedelta(days=retention_days)

    try:
        deleted = api_log_repository.delete_before(cutoff)
        logger.info("Deleted %d API log rows older than %s.", deleted, cutoff)
    except Exception as e:
        raise TaskError(
            message="Failed to purge API logs",
            details={"error": str(e), "cutoff": str(cutoff)},
        ) from e


@db_periodic_task(crontab(hour="2", minute="0"))
@lock_task("calculate-daily-stats-periodic")
def calculate_daily_stats_periodic():
    calculate_daily_stats(target_date=date.today())


@db_task()
def calculate_daily_stats(target_date: date):
    logger = logging.getLogger(LoggerName.INGESTION.value)

    try:
        calculate_daily_stats_service(target_date)
        logger.info("✅ Daily stats calculated for %s", target_date)
    except Exception as e:
        raise TaskError(
            message="Failed to calculate daily stats",
            details={"error": str(e), "target_date": str(target_date)},
        ) from e
