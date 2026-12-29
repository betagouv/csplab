from typing import Any

SCALINGO_DATABASE_CA = "/usr/share/ca-certificates/Scalingo/scalingo-database.pem"


def database_config(config: dict[str, Any], on_scalingo: bool) -> dict[str, Any]:
    if not on_scalingo:
        return config
    options = {
        **config.get("OPTIONS", {}),
        "sslmode": "verify-full",
        "sslrootcert": SCALINGO_DATABASE_CA,
    }
    return {**config, "OPTIONS": options}
