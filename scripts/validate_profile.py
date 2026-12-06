"""Load and validate the canonical public professional profile."""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = (
    "personal", "experience", "projects", "skills", "research",
    "education", "certifications", "languages",
)
TOKEN = re.compile(r"\[\[([a-z_]+)\]\]")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<!\w)\+\d[\d ()-]{7,}\d")


class UniqueSafeLoader(yaml.SafeLoader):
    """Reject duplicate mapping keys instead of silently overriding facts."""


def _mapping(loader, node, deep=False):
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ValueError(f"Duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueSafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping
)


def index(records, key="id"):
    result = {}
    for record in records:
        identifier = record[key]
        if identifier in result:
            raise ValueError(f"Duplicate {key}: {identifier}")
        result[identifier] = record
    return result


def skill_index(profile):
    return index(item for group in profile["skills"] for item in group["items"])


def role_index(profile):
    return index(role for employer in profile["experience"] for role in employer["roles"])


def project_index(profile):
    return index(profile["projects"])


def facts(profile):
    roles = role_index(profile)
    projects = project_index(profile)
    agent_range = projects["enterprise-agents"]["agents_range"]
    if agent_range is None or agent_range[0] > agent_range[1]:
        raise ValueError("enterprise-agents requires an ordered agents_range")
    assistants = projects["public-assistants"]["assistants_count"]
    if assistants is None:
        raise ValueError("public-assistants requires assistants_count")
    result = {
        "professional_title": profile["personal"]["title"].replace(" & ", " and "),
        "degree_title": profile["education"][0]["title"],
        "years_experience": profile["personal"]["years_experience"],
        "bip_team_size": roles["bip-team-leader"]["direct_reports"],
        "intellera_team_size": roles["intellera-manager"]["direct_reports"],
        "methods_senior_team_size": roles["methods-senior"]["direct_reports"],
        "methods_team_size": roles["methods-ds"]["direct_reports"],
        "agents_range": f"{agent_range[0]}–{agent_range[1]}",
        "assistants_count": assistants,
        "publications": profile["research"]["publications_count"],
        "industry_experience": ", ".join(sorted(profile["personal"]["industry"], key=str.casefold)),
    }
    if any(value is None for value in result.values()):
        raise ValueError("Referenced factual fields must not be null")
    return result


def resolve(text, profile):
    values = facts(profile)

    def replace(match):
        key = match.group(1)
        if key not in values:
            raise ValueError(f"Unknown factual token: {key}")
        return str(values[key])

    result = TOKEN.sub(replace, text)
    if "[[" in result or "]]" in result:
        raise ValueError("Malformed factual token")
    return result


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def validate_profile(profile, root=ROOT):
    schema = json.loads((root / "profile/schema.json").read_text(encoding="utf-8"))
    errors = sorted(
        Draft202012Validator(schema).iter_errors(profile),
        key=lambda error: tuple(map(str, error.absolute_path)),
    )
    if errors:
        raise ValueError("\n".join(
            f"{'/'.join(map(str, error.absolute_path))}: {error.message}"
            for error in errors
        ))

    employers = index(profile["experience"])
    role_index(profile)
    skills = skill_index(profile)
    projects = project_index(profile)
    index(profile["skills"])
    index(profile["research"]["appointments"])
    index(profile["certifications"], "url")
    index(profile["languages"], "name")
    names = [item["name"].casefold() for item in skills.values()]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate skill name")

    def check_dates(record):
        if record["end"] is not None and record["start"] > record["end"]:
            raise ValueError(f"Invalid date range: {record}")

    def check_technologies(identifiers):
        missing = set(identifiers) - skills.keys()
        if missing:
            raise ValueError(f"Unknown technology IDs: {sorted(missing)}")

    for employer in employers.values():
        check_dates(employer)
        check_technologies(employer["additional_technologies"])
        for role in employer["roles"]:
            check_dates(role)
            if role["start"] < employer["start"]:
                raise ValueError(f"Role starts before employer: {role['id']}")
            if employer["end"] and (
                role["end"] is None or role["end"] > employer["end"]
            ):
                raise ValueError(f"Role ends after employer: {role['id']}")

    sectors = set(profile["personal"]["industry"])
    for project in projects.values():
        if not set(project["industry"]) <= sectors:
            raise ValueError(f"Unknown industry: {project['id']}")

    weights = set()
    for project in projects.values():
        employer_id = project["employer_id"]
        if employer_id not in employers:
            raise ValueError(f"Unknown employer: {employer_id}")
        if project["role_id"] is not None and project["role_id"] not in {
            role["id"] for role in employers[employer_id]["roles"]
        }:
            raise ValueError(f"Invalid role reference: {project['id']}")
        weight = (employer_id, project["domain"], project["weight"])
        if weight in weights:
            raise ValueError(f"Duplicate project weight within employer and domain: {weight}")
        weights.add(weight)
        check_technologies(project["technologies"])
        if project["agents_range"] and project["agents_range"][0] > project["agents_range"][1]:
            raise ValueError(f"Invalid agent count range: {project['id']}")

    for record in profile["education"] + profile["research"]["appointments"]:
        check_dates(record)
        if "stack" in record:
            check_technologies(record["stack"])
            for role in record["roles"]:
                check_dates(role)
                if role["start"] < record["start"] or role["end"] > record["end"]:
                    raise ValueError(f"Academic role outside appointment: {role['title']}")

    # Public YAML must not contain actual email addresses, phone numbers or
    # mailto URLs. Contact details are permitted only in ignored local TeX.
    for text in _strings(profile):
        if EMAIL.search(text) or PHONE.search(text) or "mailto:" in text.lower():
            raise ValueError("Private contact information is not permitted in public profile")
        if "[[" in text or "]]" in text:
            resolve(text, profile)
    facts(profile)
    return profile


def load_profile(root=ROOT):
    data = {}
    for section in SECTIONS:
        path = root / "profile" / f"{section}.yaml"
        with path.open(encoding="utf-8") as file:
            data[section] = yaml.load(file, Loader=UniqueSafeLoader)
    return validate_profile(data, root)


if __name__ == "__main__":
    profile = load_profile()
    print(f"Validated profile: {len(profile['projects'])} projects, "
          f"{len(skill_index(profile))} skills")
