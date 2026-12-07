import json
import subprocess
import sys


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
