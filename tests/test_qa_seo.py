from scripts.qa_seo import inspect


def test_valid_page(tmp_path):
    (tmp_path / "index.html").write_text(
        '<title>Home</title><link rel="canonical" href="https://example.com/">',
        encoding="utf-8",
    )
    assert inspect(tmp_path, "https://example.com/") == (1, [])


def test_duplicate_title_and_wrong_canonical(tmp_path):
    for name in ("a", "b"):
        directory = tmp_path / name
        directory.mkdir()
        (directory / "index.html").write_text(
            '<title>Same</title><link rel="canonical" href="https://example.com/">',
            encoding="utf-8",
        )
    count, issues = inspect(tmp_path, "https://example.com/")
    assert count == 2
    assert len(issues) == 3
