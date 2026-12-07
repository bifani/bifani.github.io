from copy import deepcopy
import tomllib

import pytest
import yaml

from scripts.generate import (
    MARKER, build_context, clean_generated, employer_stack, render_all,
    tex, tex_url, write_outputs,
)
from scripts.validate_profile import load_profile

CV = "cv/build/generated/Resume.tex"


@pytest.fixture
def profile():
    return load_profile()


@pytest.fixture
def generated(profile):
    return render_all(profile)


def test_generation_is_deterministic(profile, generated):
    assert generated == render_all(profile)
    assert all(MARKER in text[:512] for text in generated.values())


def test_shared_facts_update_both_targets(profile):
    modified = deepcopy(profile)
    modified["experience"][0]["roles"][0]["direct_reports"] = 18
    modified["research"]["publications_count"] = 750
    output = render_all(modified)
    assert "18 Data Scientists" in output[CV]
    assert "18 Data Scientists" in output["hugo/content/experience.md"]
    assert "18 Data Scientists" not in output["hugo/content/_index.md"]
    assert "750 peer-reviewed publications" in output[CV]
    assert "750 peer-reviewed scientific publications" in output["hugo/content/research.md"]


def test_technology_stack_is_derived(profile):
    modified = deepcopy(profile)
    modified["projects"][0]["technologies"].append("fastapi")
    assert "fastapi" in employer_stack(modified, modified["experience"][0])
    output = render_all(modified)
    assert "FastAPI" in output["hugo/content/projects/enterprise-agents.md"]
    assert "FastAPI" in output["hugo/content/experience.md"]


def test_certification_links_shared(profile, generated):
    for cert in profile["certifications"]:
        assert cert["url"] in generated["hugo/content/qualifications.md"]
        assert tex_url(cert["url"]) in generated[CV]


def test_config_and_project_metadata(profile, generated):
    config = tomllib.loads(generated["hugo/config.toml"])
    assert config["theme"] == "anatole"
    assert config["params"]["customCss"] == ["css/responsive.css"]
    assert config["params"]["profileEmployers"] == [x["company"] for x in profile["experience"]]
    assert not any(item["url"] == "/cv/" for item in config["menu"]["main"])
    assert "hugo/content/cv.md" not in generated
    assert "Download CV (PDF)" not in generated["hugo/content/_index.md"]
    assert any(item["url"].endswith("/photogallery/") for item in config["menu"]["main"])
    for project in profile["projects"]:
        if project["featured"]:
            document = generated[f"hugo/content/projects/{project['id']}.md"]
            metadata = yaml.safe_load(document.split("---", 2)[1])
            assert "date" not in metadata
            assert isinstance(metadata["weight"], int)


def test_private_values_are_not_generated(tmp_path, generated):
    local = tmp_path / "cv/personal.local.tex"
    local.parent.mkdir()
    local.write_text(r"\renewcommand{\privateemail}{private-sentinel@example.invalid}")
    write_outputs(generated, tmp_path)
    assert all("private-sentinel" not in text for text in generated.values())
    assert "private-sentinel" in local.read_text()
    assert r"\ifdefined\PrivateCV" in generated[CV]
    assert r"\def\PrivateCV{1}" in generated["cv/build/generated/PrivateResume.tex"]


def test_only_managed_output_is_removed(tmp_path, generated):
    write_outputs(generated, tmp_path)
    unrelated = tmp_path / "hugo/content/notes.md"
    unrelated.write_text("Manually authored notes")
    stale = tmp_path / "hugo/content/projects/stale.md"
    stale.write_text(f"---\ngenerated_by: {MARKER}\n---\n")
    write_outputs(generated, tmp_path)
    assert not stale.exists()
    assert unrelated.exists()
    clean_generated(tmp_path)
    assert unrelated.exists()
    assert not (tmp_path / CV).exists()


def test_refuse_to_overwrite_unmanaged_file(tmp_path, generated):
    path = tmp_path / "hugo/content/about.md"
    path.parent.mkdir(parents=True)
    path.write_text("Manual page")
    with pytest.raises(FileExistsError, match="unmanaged"):
        write_outputs(generated, tmp_path)


def test_tex_escaping():
    assert tex("R&D_100% {x}") == r"R\&D\_100\% \{x\}"
    assert tex_url("https://example.invalid?a=1&b=2") == r"https://example.invalid?a=1\&b=2"


def test_scientific_publication_markup(generated):
    assert r"K\*⁰" in generated["hugo/content/research.md"]
    assert r"K^{*0}" in generated[CV]


def test_publication_links(profile, generated):
    for publication in profile["research"]["publications"]:
        url = ("https://doi.org/" + publication["doi"]
               if "doi" in publication else publication["url"])
        assert url in generated["hugo/content/research.md"]
        assert tex_url(url) in generated[CV]


def test_cloud_provider_summary(generated):
    experience = generated["hugo/content/experience.md"]
    bip_stack = next(line for line in experience.splitlines()
                     if line.startswith("**Technology stack:**"))
    for provider in ("Azure", "AWS", "GCP"):
        assert provider in bip_stack
        assert bip_stack.count(provider) == 1
    for service in ("Azure OpenAI", "Azure AI Search", "AWS S3", "AWS Lambda"):
        assert service not in bip_stack
    project = generated["hugo/content/projects/enterprise-agents.md"]
    assert "Azure" in next(line for line in project.splitlines()
                           if line.startswith("**Technology stack:**"))
    assert "Azure AI Search" not in project
    assert "Client names are omitted for confidentiality." not in generated["hugo/content/projects/_index.md"]
    assert "Azure, AWS, GCP" in generated["hugo/content/expertise.md"]
    assert "Azure AI Search" not in generated["hugo/content/expertise.md"]


def test_home_and_about_editorial_scope(generated):
    home = generated["hugo/content/_index.md"]
    about = generated["hugo/content/about.md"]
    assert "15 Data Scientists" not in home
    assert "Explore my" not in home
    assert "tool calling" not in about
    assert "technical standards" not in about


def test_canonical_stack_order(profile, generated):
    stack = build_context(profile)["stack_names"]
    ids = ["docker", "aws", "python", "microsoft-azure", "langgraph",
           "sql", "git", "microsoft-azure", "google-cloud-platform",
           "aws", "pandas", "deepeval"]
    expected = ("Python, SQL; LangGraph; DeepEval; pandas; Azure, AWS, GCP; "
                "Git, Docker")
    assert stack(ids) == stack(list(reversed(ids))) == stack(ids + ids) == expected
    assert stack([]) == ""
    for employer in profile["experience"]:
        value = stack(employer_stack(profile, employer))
        assert value in generated["hugo/content/experience.md"]
        assert tex(value) in generated[CV]
    for item in profile["research"]["appointments"]:
        value = stack(item["stack"])
        assert value in generated["hugo/content/research.md"]
    for project in profile["projects"]:
        if project["featured"] and project["technologies"]:
            value = stack(project["technologies"])
            assert value in generated[f"hugo/content/projects/{project['id']}.md"]


def test_simplified_skill_catalog(generated):
    skills = generated["hugo/content/expertise.md"]
    for removed in ("GitLab", "GitHub Actions", "Azure DevOps", "Azure AI Search", "AWS S3"):
        assert removed not in skills
    assert "GitHub Copilot" in skills
    assert skills.index("LangGraph") < skills.index("RAG")
    assert skills.index("scikit-learn") < skills.index("supervised and unsupervised learning")
    assert skills.index("GitHub Copilot") < skills.index("code review")


def test_industry_taxonomy(profile, generated):
    expected = ", ".join(sorted(profile["personal"]["industry"], key=str.casefold))
    assert expected in generated["hugo/content/about.md"]
    assert tex(expected) in generated[CV]
    for project in profile["projects"]:
        assert set(project["industry"]) <= set(profile["personal"]["industry"])
        if project["featured"]:
            document = generated[f"hugo/content/projects/{project['id']}.md"]
            if project["industry"]:
                assert "**Sector:** " + ", ".join(sorted(project["industry"])) in document
            else:
                assert "**Project context:** " + project["context"] in document


def test_analytics_config(profile, generated):
    config = tomllib.loads(generated["hugo/config.toml"])
    assert config["params"]["analytics"]["shinystatId"] == profile["personal"]["analytics"]["shinystat_id"]
    assert config["params"]["analytics"]["enabled"] is True
    assert profile["personal"]["analytics"]["shinystat_id"] not in generated[CV]


def test_shinystat_template():
    from scripts.validate_profile import ROOT

    partial = (ROOT / "hugo/layouts/partials/analytics.html").read_text()
    assert "hugo.IsProduction" in partial
    assert 'https://bifani.github.io/' in partial
    assert "https://codice.shinystat.com/cgi-bin/getcod.cgi" in partial
    assert "<noscript>" in partial
    assert "https://www.shinystat.com/en/" in partial
    assert not (ROOT / "hugo/static/js/analytics.js").exists()
    assert "opt-out.html" in (ROOT / "hugo/content/privacy.md").read_text()


def test_scientific_qualification_is_cv_only(profile, generated):
    assert tex(profile["research"]["qualification"]) in generated[CV]
    for path, content in generated.items():
        if path.startswith("hugo/"):
            assert "Italian National Scientific Qualification" not in content
            assert profile["research"]["qualification"] not in content


def test_project_domain_order(profile, generated):
    expected = ["Generative & Agentic AI","Machine Learning","Mathematical Optimisation","Data Analytics","Software Engineering"]
    for employer in profile["experience"]:
        projects = [p for p in profile["projects"]
                    if p["employer_id"] == employer["id"] and p["featured"]]
        def rank(project):
            doc = generated[f"hugo/content/projects/{project['id']}.md"]
            return yaml.safe_load(doc.split("---", 2)[1])["weight"]
        ordered = sorted(projects, key=rank)
        assert ordered == sorted(projects, key=lambda p: (
            expected.index(p["domain"]), p["weight"], p["id"]))
    modified = deepcopy(profile)
    modified["projects"].reverse()
    assert render_all(modified) == generated


def test_project_domain_navigation(profile, generated):
    config = tomllib.loads(generated["hugo/config.toml"])
    assert config["params"]["projectDomains"] == [
        "Generative & Agentic AI", "Machine Learning", "Mathematical Optimisation",
        "Data Analytics", "Software Engineering",
    ]
    for project in profile["projects"]:
        if project["featured"]:
            doc = generated[f"hugo/content/projects/{project['id']}.md"]
            metadata = yaml.safe_load(doc.split("---", 2)[1])
            assert metadata["domain"] == project["domain"]


def test_streamlined_skill_taxonomy(profile, generated):
    groups = profile["skills"]
    assert len(groups) == 9
    names = {item["id"]: item["name"] for group in groups for item in group["items"]}
    assert len(names) == 68
    assert names["anthropic"] == "Anthropic SDK"
    assert names["pandas"] == "pandas"
    assert names["nlp"] == "NLP (including NER)"
    assert names["etl"] == "ETL & data pipelines"
    assert not set(["llms","clustering","ner","data-pipelines","skills-and-instructions","pycharm","windows","macos","jira","confluence","markdown"]) & names.keys()
    for group in groups:
        value = ", ".join(item["name"] for item in group["items"])
        assert value in generated["hugo/content/expertise.md"]
        assert tex(value) in generated[CV]


def test_professional_social_links_only(profile, generated):
    config = tomllib.loads(generated["hugo/config.toml"])
    assert [item["title"] for item in config["params"]["socialIcons"]] == ["LinkedIn", "GitHub"]
    assert [item["url"] for item in config["params"]["socialIcons"]] == [
        profile["personal"]["links"]["linkedin"], profile["personal"]["links"]["github"],
    ]
