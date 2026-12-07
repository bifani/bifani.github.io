from scripts.qa_seo import inspect, inspect_crawler


def test_valid_page(tmp_path):
    (tmp_path / "index.html").write_text(
        '<meta name="description" content="Home page"><title>Home</title><link rel="canonical" href="https://example.com/">',
        encoding="utf-8",
    )
    assert inspect(tmp_path, "https://example.com/") == (1, [])


def test_duplicate_title_and_wrong_canonical(tmp_path):
    for name in ("a", "b"):
        directory = tmp_path / name
        directory.mkdir()
        (directory / "index.html").write_text(
            '<meta name="description" content="Example"><title>Same</title><link rel="canonical" href="https://example.com/">',
            encoding="utf-8",
        )
    count, issues = inspect(tmp_path, "https://example.com/")
    assert count == 2
    assert len(issues) == 3


def test_first_page_redirect(tmp_path):
    directory = tmp_path / "page" / "1"
    directory.mkdir(parents=True)
    (directory / "index.html").write_text(
        '<link rel="canonical" href="https://example.com/">'
        '<meta http-equiv="refresh" content="0; url=https://example.com/">',
        encoding="utf-8",
    )
    assert inspect(tmp_path, "https://example.com/") == (1, [])


def test_social_metadata_findings(tmp_path):
    (tmp_path / "index.html").write_text(
        '<meta name="description" content="Home"><title>Home</title>'
        '<link rel="canonical" href="https://example.com/">'
        '<meta property="og:title" content="Home">'
        '<meta property="og:title" content="Duplicate">',
        encoding="utf-8",
    )
    social = []
    assert inspect(tmp_path, "https://example.com/", social) == (1, [])
    assert len(social) == 5
    assert any("og:title" in issue for issue in social)


def test_crawler_baseline(tmp_path):
    assert len(inspect_crawler(tmp_path, "https://example.com/")) == 2
    (tmp_path / "sitemap.xml").write_text(
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        '<url><loc>https://example.com/</loc></url></urlset>', encoding="utf-8"
    )
    (tmp_path / "robots.txt").write_text(
        "User-agent: *\nSitemap: https://example.com/sitemap.xml\n", encoding="utf-8"
    )
    assert inspect_crawler(tmp_path, "https://example.com/") == []


def test_strict_crawler_exit(tmp_path, monkeypatch):
    import pytest
    from scripts.qa_seo import main

    (tmp_path / "index.html").write_text(
        '<title>Home</title><meta name="description" content="Home">'
        '<link rel="canonical" href="https://example.com/">', encoding="utf-8"
    )
    monkeypatch.setattr("sys.argv", [
        "qa_seo", str(tmp_path), "--base-url", "https://example.com/", "--strict-crawler"
    ])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 1


def test_jsonld_profile(tmp_path):
    from scripts.qa_seo import inspect_jsonld

    page = tmp_path / "index.html"
    page.write_text('<script type="application/ld+json">{bad}</script>', encoding="utf-8")
    assert len(inspect_jsonld(tmp_path, "https://example.com/")) == 2
    page.write_text(
        '<script type="application/ld+json">'
        '{"@context":"https://schema.org","@type":"ProfilePage","url":"https://example.com/",'
        '"mainEntity":{"@type":"Person","name":"Example","url":"https://example.com/",'
        '"@id":"https://example.com/#person"}}</script>', encoding="utf-8"
    )
    assert inspect_jsonld(tmp_path, "https://example.com/") == []
