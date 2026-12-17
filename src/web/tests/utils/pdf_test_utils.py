from pathlib import Path

import pytest

from infrastructure.factories.seed_demo_organisme import _pdf_texte


def create_minimal_valid_pdf() -> bytes:
    return _pdf_texte(
        [
            ("Test CV Content", True),
            ("Software Engineer", False),
            ("Tech Company", False),
            ("Python, Django, PostgreSQL", False),
        ],
        None,
    )


@pytest.fixture
def cv_pdf_path(tmp_path: Path) -> Path:
    pdf_file = tmp_path / "cv.pdf"
    pdf_file.write_bytes(create_minimal_valid_pdf())
    return pdf_file
