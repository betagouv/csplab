import os
import re
import subprocess
import sys
from pathlib import Path

FORBIDDEN_FILES = re.compile(
    r".+\.(7z|bak|bz2|csv|db|docx?|dump|eml|feather|gz|jsonl|mbox|msg|ndjson|od[st]|parquet"
    r"|pdf|pgdump|pgsql|pickle|rar|rdb|rtf|sqlite3?|tar|tgz|tsv|xls[mx]?|xz|zip|zst)",
    re.IGNORECASE,
)
ALLOWED_FILES = re.compile(
    r"src/ingestion/data/.+\.csv"
    r"|src/ocr/tests/fixtures/test_sample\.pdf"
    r"|src/web/infrastructure/factories/seed_documents/cv\.pdf"
    r"|src/web/presentation/static/recruteur/sample-cv\.pdf"
)
DUMP_SIGNATURES = (b"PGDMP", b"SQLite format 3\0", b"REDIS0", b"\x1f\x8b", b"PK\x03\x04")

ALLOWED_EMAILS = re.compile(
    r".+@([\w-]+\.)*example\.com"
    r"|.+@demo\.candidat\.fr|.+\.gouv\.fr@yopmail\.com"
    r"|(ops\.)?csplab@beta\.gouv\.fr|notifications@csplab\.incubateur\.net|git@github\.com",
    re.IGNORECASE,
)
ALLOWED_PHONES = re.compile(
    r"(0|(\+|00)33(\(0\))?)"
    r"(102030405|123456789|(19900|26191|35301|46571|53649|63998)\d{4})"
)


SEPARATOR = r"[ \u00a0\u2009\u202f-]"
PHONE_SEPARATOR = rf"(?:\.|{SEPARATOR})"


def strip_separators(value):
    return re.sub(PHONE_SEPARATOR, "", value).upper()


def is_valid_nir(nir):
    number = nir[:-2].replace("2A", "19").replace("2B", "18")
    return 97 - int(number) % 97 == int(nir[-2:])


def is_valid_iban(iban):
    return int("".join(str(int(char, 36)) for char in iban[4:] + iban[:4])) % 97 == 1


CONTENT_RULES = {
    "SQL dump": (
        r"(?m)^(?:-- (?:PostgreSQL database|MySQL|MariaDB) dump|COPY \S.* FROM stdin;)",
        bool,
    ),
    "email address": (
        r"(?<![\w.%+-])[\w.%+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}",
        lambda email: not ALLOWED_EMAILS.fullmatch(email),
    ),
    "phone number": (
        rf"(?a)(?<![\w.+/-])(?:(?:\+|00)33{PHONE_SEPARATOR}?(?:\(0\){PHONE_SEPARATOR}?)?|0)[1-9]"
        rf"(?:{PHONE_SEPARATOR}?\d{{2}}){{4}}(?![\w-]|\.\d)",
        lambda phone: not ALLOWED_PHONES.fullmatch(strip_separators(phone)),
    ),
    "social security number": (
        rf"(?ai)(?<![\w.-])[12]{SEPARATOR}?\d{{2}}{SEPARATOR}?(?:0[1-9]|1[0-2]|[2-9]\d)"
        rf"{SEPARATOR}?(?:\d{{2}}|2[AB])(?:{SEPARATOR}?\d{{3}}){{2}}{SEPARATOR}?\d{{2}}"
        r"(?![\w-]|\.\d)",
        lambda nir: is_valid_nir(strip_separators(nir)),
    ),
    "IBAN": (
        rf"(?ai)(?<!\w)FR\d{{2}}(?:{SEPARATOR}?[0-9A-Z]{{4}}){{5}}{SEPARATOR}?[0-9A-Z]{{3}}(?!\w)",
        lambda iban: is_valid_iban(strip_separators(iban)),
    ),
}


def check_file(path, content):
    if FORBIDDEN_FILES.fullmatch(path) and not ALLOWED_FILES.fullmatch(path):
        yield 1, "forbidden file type"
    if content.startswith(DUMP_SIGNATURES):
        yield 1, "dump or archive content"
    if b"\0" in content[:8000]:
        return
    text = content.decode(errors="replace")
    for rule, (pattern, is_finding) in CONTENT_RULES.items():
        for match in re.finditer(pattern, text):
            if is_finding(match[0]):
                yield text.count("\n", 0, match.start()) + 1, rule


def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], text=True)
    findings = [
        (path, line, rule)
        for path in tracked.split("\0")
        if Path(path).is_file()
        for line, rule in check_file(path, Path(path).read_bytes())
    ]
    in_github = "GITHUB_ACTIONS" in os.environ
    template = "::error file={},line={}::{}" if in_github else "{}:{}: {}"
    for finding in findings:
        print(template.format(*finding))
    if findings:
        sys.exit("See docs/guides/personal_data.md")


if __name__ == "__main__":
    main()
