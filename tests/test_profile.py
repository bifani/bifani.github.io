from copy import deepcopy

import pytest
import yaml

from scripts.validate_profile import UniqueSafeLoader, load_profile, validate_profile


@pytest.fixture
def profile():
    return load_profile()


def test_profile_is_valid(profile):
    assert validate_profile(profile) == profile
    assert len(profile["projects"]) == 19
    assert len(profile["certifications"]) == 6


def test_unknown_reference(profile):
    broken = deepcopy(profile)
    broken["projects"][0]["technologies"].append("unknown-tool")
    with pytest.raises(ValueError, match="Unknown technology"):
        validate_profile(broken)


def test_invalid_role_reference(profile):
    broken = deepcopy(profile)
    broken["projects"][0]["role_id"] = "methods-ds"
    with pytest.raises(ValueError, match="Invalid role reference"):
        validate_profile(broken)


def test_dates(profile):
    broken = deepcopy(profile)
    broken["experience"][1]["end"] = "2001-01"
    with pytest.raises(ValueError, match="Invalid date range"):
        validate_profile(broken)


def test_duplicate_ids(profile):
    broken = deepcopy(profile)
    broken["projects"].append(broken["projects"][0])
    with pytest.raises(ValueError, match="Duplicate id"):
        validate_profile(broken)


def test_duplicate_yaml_keys():
    with pytest.raises(ValueError, match="Duplicate YAML key"):
        yaml.load("name: A\nname: B\n", Loader=UniqueSafeLoader)


def test_private_field_rejected(profile):
    broken = deepcopy(profile)
    broken["personal"]["phone"] = "synthetic"
    with pytest.raises(ValueError, match="Additional properties"):
        validate_profile(broken)


def test_private_contact_in_public_prose_rejected(profile):
    broken = deepcopy(profile)
    broken["personal"]["web_about"] += " test@example.invalid"
    with pytest.raises(ValueError, match="Private contact"):
        validate_profile(broken)


def test_unresolved_fact_rejected(profile):
    broken = deepcopy(profile)
    broken["personal"]["cv_summary"] += " [[unknown_fact]]"
    with pytest.raises(ValueError, match="Unknown factual token"):
        validate_profile(broken)
