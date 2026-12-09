import json
import subprocess
import sys

import pytest


def test_visual_comparison(tmp_path):
    baseline = tmp_path / "baseline.json"
    candidate = tmp_path / "candidate.json"
    baseline.write_text(json.dumps({"same": "a", "changed": "b", "removed": "c"}))
    candidate.write_text(json.dumps({"same": "a", "changed": "d", "added": "e"}))
    command = [
        sys.executable,
        "-m",
        "scripts.qa_visual_compare",
        str(baseline),
        str(candidate),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    assert json.loads(result.stdout) == {
        "added": ["added"],
        "removed": ["removed"],
        "changed": ["changed"],
    }
    assert subprocess.run([*command, "--strict"], check=False).returncode == 1
    candidate.write_text(baseline.read_text())
    assert subprocess.run([*command, "--strict"], check=False).returncode == 0


@pytest.mark.parametrize("invalid_manifest", ["baseline", "candidate"])
def test_visual_comparison_rejects_invalid_json(tmp_path, invalid_manifest):
    baseline = tmp_path / "baseline.json"
    candidate = tmp_path / "candidate.json"
    baseline.write_text(json.dumps({"page": "reference"}))
    candidate.write_text(json.dumps({"page": "current"}))
    (tmp_path / f"{invalid_manifest}.json").write_text("{invalid json")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.qa_visual_compare",
            str(baseline),
            str(candidate),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "JSONDecodeError" in result.stderr
