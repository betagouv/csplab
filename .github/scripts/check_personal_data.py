#!/usr/bin/env python3
"""Fail when a tracked file looks like a data dump or contains personal data.

The repository and its CI logs are public: findings never include the matched value.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

FORBIDDEN_EXTENSIONS = (
    # Database dumps
    ".dump", ".pgdump", ".pgsql", ".bak", ".rdb", ".db", ".sqlite", ".sqlite3",
    # Archives
    ".7z", ".bz2", ".gz", ".rar", ".tar", ".tgz", ".xz", ".zip", ".zst",
    # Data exports
    ".csv", ".feather", ".jsonl", ".ndjson", ".ods", ".parquet", ".pickle", ".tsv", ".xls",
    ".xlsm", ".xlsx",
    # Documents and mailboxes
    ".doc", ".docx", ".eml", ".mbox", ".msg", ".odt", ".pdf", ".rtf",
)  # fmt: skip

# Exempt from the extension rule only: their content is still checked.
ALLOWED_FILES = re.compile(
    r"src/ingestion/data/.+\.csv"
    r"|src/ocr/tests/fixtures/test_sample\.pdf"
    r"|src/web/infrastructure/factories/seed_documents/cv\.pdf"
    r"|src/web/presentation/static/recruteur/sample-cv\.pdf"
)

DUMP_SIGNATURES = (
    b"PGDMP",
    b"SQLite format 3\0",
    b"REDIS0",
    b"\x1f\x8b",
    b"PK\x03\x04",
)
SQL_DUMP = re.compile(
    r"^(?:-- (?:PostgreSQL database|MySQL|MariaDB) dump|COPY \S.* FROM stdin;)",
    re.MULTILINE,
)

EMAIL = re.compile(r"(?<![\w.%+-])[\w.%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})")
FICTITIOUS_DOMAINS = re.compile(
    r"(?:.+\.)?(?:example|exemple)\.(?:com|org|net|fr|gouv\.fr)"
    r"|.+\.(?:example|invalid|test)"
    r"|gouv\.fr|yopmail\.com|(?:demo\.)?candidat\.fr|o123\.ingest\.sentry\.io"
)
# Shared mailboxes only, never the address of a person.
ALLOWED_EMAILS = {
    "chg.tj-paris@justice.fr",
    "csplab@beta.gouv.fr",
    "git@github.com",
    "ops.csplab@beta.gouv.fr",
    "recrutement@ac-dijon.fr",
}

PHONE = re.compile(
    r"(?<![\w.+/-])(?:(?:\+|00)33[ .-]?(?:\(0\)[ .-]?)?|0)"
    r"([1-9](?:[ .-]?[0-9]{2}){4})(?![\w-]|\.[0-9])"
)
# Two dummy numbers, then the ranges Arcep reserves for fiction.
FICTITIOUS_PHONES = re.compile(
    r"102030405|123456789|(?:19900|26191|35301|46571|53649|63998)[0-9]{4}"
)

NIR = re.compile(
    r"(?<![\w.-])([12] ?[0-9]{2} ?(?:0[1-9]|1[0-2]|[2-9][0-9]) ?(?:[0-9]{2}|2[AB])"
    r" ?[0-9]{3} ?[0-9]{3}) ?([0-9]{2})(?![\w-]|\.[0-9])"
)
IBAN = re.compile(r"(?<!\w)FR[0-9]{2}(?: ?[0-9A-Z]{4}){5} ?[0-9A-Z]{3}(?!\w)")


def is_real_email(match):
    return (
        match[0].lower() not in ALLOWED_EMAILS
        and not FICTITIOUS_DOMAINS.fullmatch(match[1].lower())
    )


def is_real_phone(match):
    return not FICTITIOUS_PHONES.fullmatch(re.sub(r"[ .-]", "", match[1]))


def is_valid_nir(match):
    number = match[1].replace(" ", "").replace("2A", "19").replace("2B", "18")
    return 97 - int(number) % 97 == int(match[2])


def is_valid_iban(match):
    iban = match[0].replace(" ", "")
    return int("".join(str(int(char, 36)) for char in iban[4:] + iban[:4])) % 97 == 1


CONTENT_RULES = (
    ("SQL dump", SQL_DUMP, lambda match: True),
    ("email address", EMAIL, is_real_email),
    ("phone number", PHONE, is_real_phone),
    ("social security number", NIR, is_valid_nir),
    ("IBAN", IBAN, is_valid_iban),
)


def check_file(path, content):
    """Return the (line, rule) findings of a file."""
    findings = []
    if path.lower().endswith(FORBIDDEN_EXTENSIONS) and not ALLOWED_FILES.fullmatch(path):
        findings.append((1, "forbidden file type"))
    if content.startswith(DUMP_SIGNATURES):
        findings.append((1, "dump or archive content"))
    if b"\0" in content[:8000]:
        return findings
    text = content.decode("utf-8", errors="replace")
    for rule, pattern, is_finding in CONTENT_RULES:
        lines = {
            text.count("\n", 0, match.start()) + 1
            for match in pattern.finditer(text)
            if is_finding(match)
        }
        findings.extend((line, rule) for line in sorted(lines))
    return findings


def main():
    tracked = subprocess.run(
        ["git", "ls-files", "-z"], check=True, capture_output=True
    ).stdout
    in_github = os.environ.get("GITHUB_ACTIONS") == "true"
    count = 0
    for path in filter(None, os.fsdecode(tracked).split("\0")):
        file = Path(path)
        # Submodules are directories, and a file can be deleted but not staged yet
        if not file.is_file():
            continue
        for line, rule in check_file(path, file.read_bytes()):
            count += 1
            if in_github:
                print(f"::error file={path},line={line},title=Personal data::{rule}")
            else:
                print(f"{path}:{line}: {rule}")
    if count:
        print(f"{count} finding(s). See docs/guides/personal_data.md")
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main())
