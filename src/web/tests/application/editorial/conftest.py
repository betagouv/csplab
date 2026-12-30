import logging

import pytest
from django.core.cache import cache

from config.logger_names import LoggerName
from tests.utils.editorial_storage import editorial_bucket  # noqa: F401


@pytest.fixture(autouse=True)
def clear_reported_errors():
    cache.clear()


@pytest.fixture
def editorial_logs(caplog):
    logger = logging.getLogger(LoggerName.EDITORIAL.value)
    logger.addHandler(caplog.handler)
    yield caplog
    logger.removeHandler(caplog.handler)
