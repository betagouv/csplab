from typing import Protocol

from domain.commons.entities.audit_log import AuditLog


class IAuditLogRepository(Protocol):
    def store_log(self, audit_log: AuditLog) -> None: ...
