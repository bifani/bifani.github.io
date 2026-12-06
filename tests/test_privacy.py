from pathlib import Path

import pytest

from scripts.qa_privacy import check_sensitive, check_tree, private_path


@pytest.mark.parametrize("value", [
    "private-fixture@example.invalid", "Date of birth: 01/01/2000",
    "/home/localuser/file.tex", "PRIVATEPHONEFIXTURE",
])
def test_private_text_rejected(value):
    with pytest.raises(ValueError):
        check_sensitive(value)


@pytest.mark.parametrize("value", [
    "cv/personal.local.tex", "cv/personal.test.local.tex",
    "documents/PRIVATE_cv.PDF", "cv/build/public/test.pdf", ".env",
])
def test_private_paths(value):
    assert private_path(value)


def test_public_tree(tmp_path: Path):
    folder = tmp_path / "documents"
    folder.mkdir()
    (folder / "Simone_Bifani_CV.pdf").write_bytes(b"%PDF-1.5")
    check_tree(tmp_path)
    (folder / "extra.bin").write_bytes(b"%PDF-1.5")
    with pytest.raises(ValueError):
        check_tree(tmp_path)


def test_public_text_allowed():
    check_sensitive("Senior Data Scientist | Rome, Italy")
