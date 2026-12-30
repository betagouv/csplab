from ddd.domain_errors import DomainError


class UnsupportedVersionError(DomainError):
    def __init__(self, name: str, version: object, supported: int):
        super().__init__(
            f"{name}: format version {version!r} is not supported "
            f"(supported version: {supported})"
        )
