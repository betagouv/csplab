import logging

import pytest
from django.core.cache import cache

from config.logger_names import LoggerName


@pytest.fixture(autouse=True)
def clear_reported_errors():
    cache.clear()


@pytest.fixture
def editorial_logs(caplog):
    logger = logging.getLogger(LoggerName.EDITORIAL.value)
    logger.addHandler(caplog.handler)
    yield caplog
    logger.removeHandler(caplog.handler)
