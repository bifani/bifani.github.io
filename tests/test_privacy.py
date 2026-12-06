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


def test_public_pdf_urls():
    from scripts.qa_public import check_pdf_urls
    from scripts.validate_profile import load_profile

    profile = load_profile()
    urls = [profile["personal"]["links"][key]
            for key in ("linkedin", "website", "scholar")]
    urls += [cert["url"] for cert in profile["certifications"]]
    urls += ["https://doi.org/" + item["doi"] if "doi" in item else item["url"]
             for item in profile["research"]["publications"]]
    report = "Page Type URL\n" + "\n".join(f"1 Annotation {url}" for url in urls)
    check_pdf_urls(report, profile)
    for extra in ("mailto:private@example.invalid", "file:///home/user/private.pdf",
                  "https://example.invalid/unapproved"):
        with pytest.raises(ValueError):
            check_pdf_urls(report + "\n1 Annotation " + extra, profile)
    with pytest.raises(ValueError):
        check_pdf_urls(report.rsplit("\n", 1)[0], profile)
