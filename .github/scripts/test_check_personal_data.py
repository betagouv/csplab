import unittest

from check_personal_data import check_file

# Split so that the check does not flag this very file
PERSON_EMAIL = "jeanne.martin" + "@gmail.com"
PHONE = "06 12 34" + " 56 78"
NIR = "2 55 08 14 168" + " 025 38"
CORSICAN_NIR = "1 85 05 2A 123" + " 456 33"
IBAN = "FR76 3000 6000 0112" + " 3456 7890 189"


def rules(path, content):
    return [rule for _, rule in check_file(path, content.encode())]


class CheckFileTest(unittest.TestCase):
    def test_flags_personal_data(self):
        for value, rule in (
            (PERSON_EMAIL, "email address"),
            (PHONE, "phone number"),
            ("+33 6 12 34" + " 56 78", "phone number"),
            (NIR, "social security number"),
            (NIR.replace(" ", ""), "social security number"),
            (CORSICAN_NIR, "social security number"),
            (IBAN, "IBAN"),
        ):
            with self.subTest(rule=rule, value=value):
                self.assertEqual(rules("a.py", f'x = "{value}"\n'), [rule])

    def test_reports_the_line(self):
        content = f"a\nb\n{PERSON_EMAIL}\n".encode()
        self.assertEqual(check_file("a.md", content), [(3, "email address")])

    def test_accepts_fictitious_data(self):
        for value in (
            "marie@exemple.gouv.fr",
            "marie@example.com",
            "Csplab@beta.gouv.fr",
            "0102030405",
            "06 39 98 12 34",
            NIR[:-2] + "39",
            IBAN[:-1] + "8",
            "6f0612345678ab",
        ):
            with self.subTest(value=value):
                self.assertEqual(rules("a.py", value), [])

    def test_flags_a_lookalike_domain(self):
        self.assertEqual(rules("a.py", "marie@" + "monexemple.fr"), ["email address"])

    def test_flags_dumps(self):
        for path, content, rule in (
            ("dumps/prod.dump", b"", "forbidden file type"),
            ("dumps/prod.tar.gz", b"", "forbidden file type"),
            ("export.CSV", b"id\n", "forbidden file type"),
            ("renamed.txt", b"PGDMP\x01\x0e\x00", "dump or archive content"),
            ("renamed.txt", b"\x1f\x8b\x08\x00", "dump or archive content"),
            ("a.sql", b"--\n-- PostgreSQL database dump\n", "SQL dump"),
            ("a.sql", b"COPY public.users (id) FROM stdin;\n", "SQL dump"),
        ):
            with self.subTest(path=path, content=content):
                self.assertEqual([r for _, r in check_file(path, content)], [rule])

    def test_checks_the_content_of_allowed_files(self):
        path = "src/ingestion/data/ars/regions.csv"
        self.assertEqual(rules(path, "id,nom\n"), [])
        self.assertEqual(rules(path, PERSON_EMAIL), ["email address"])


if __name__ == "__main__":
    unittest.main()
