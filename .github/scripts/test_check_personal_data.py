import pytest
from check_personal_data import check_file

NIR = "2 55 08 14 168" + " 025 38"
IBAN = "FR76 3000 6000 0112" + " 3456 7890 189"


@pytest.mark.parametrize(
    "path, value, rule",
    [
        ("a.py", "jeanne.martin" + "@gmail.com", "email address"),
        ("a.py", "marie@" + "exemple.gouv.fr", "email address"),
        ("a.py", "marie@" + "monexample.com", "email address"),
        ("src/ingestion/data/a.csv", "marie@" + "gmail.com", "email address"),
        ("a.py", "06 12 34" + " 56 78", "phone number"),
        ("a.py", "+33 6 12 34" + " 56 78", "phone number"),
        ("a.py", NIR, "social security number"),
        ("a.py", NIR.replace(" ", ""), "social security number"),
        ("a.py", "1 85 05 2A 123" + " 456 33", "social security number"),
        ("a.py", IBAN, "IBAN"),
        ("a.sql", "-- PostgreSQL database dump", "SQL dump"),
        ("a.sql", "COPY public.users (id) FROM stdin;", "SQL dump"),
    ],
)
def test_flags_content(path, value, rule):
    assert list(check_file(path, f"a\n{value}\n".encode())) == [(2, rule)]


@pytest.mark.parametrize(
    "value",
    [
        "marie@example.com",
        "Csplab@beta.gouv.fr",
        "0102030405",
        "+33 6 39 98 12 34",
        NIR[:-2] + "39",
        IBAN[:-1] + "8",
        "6f0612345678ab",
    ],
)
def test_accepts_fictitious_data(value):
    assert list(check_file("a.py", value.encode())) == []


@pytest.mark.parametrize(
    "path, content, rule",
    [
        ("dumps/prod.tar.gz", b"", "forbidden file type"),
        ("export.CSV", b"id\n", "forbidden file type"),
        ("renamed.txt", b"PGDMP\x01\x0e\x00", "dump or archive content"),
    ],
)
def test_flags_files(path, content, rule):
    assert list(check_file(path, content)) == [(1, rule)]
