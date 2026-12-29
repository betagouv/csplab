from config.settings._database import SCALINGO_DATABASE_CA, database_config

CONFIG = {
    "ENGINE": "django.db.backends.postgresql",
    "HOST": "db.example.com",
    "OPTIONS": {"sslmode": "prefer"},
}


def test_off_scalingo_keeps_the_config():
    assert database_config(CONFIG, on_scalingo=False) == CONFIG


def test_scalingo_verifies_the_server_certificate():
    config = database_config(CONFIG, on_scalingo=True)

    assert config["OPTIONS"] == {
        "sslmode": "verify-full",
        "sslrootcert": SCALINGO_DATABASE_CA,
    }
    assert config["HOST"] == "db.example.com"


def test_scalingo_without_options_in_the_url():
    config = database_config({"HOST": "db.example.com"}, on_scalingo=True)

    assert config["OPTIONS"]["sslmode"] == "verify-full"
