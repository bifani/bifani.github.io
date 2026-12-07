"""Compare two visual capture manifests without modifying either baseline."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
    if not baseline or not candidate:
        parser.error("Both manifests must be nonempty")
    added = sorted(candidate.keys() - baseline.keys())
    removed = sorted(baseline.keys() - candidate.keys())
    changed = sorted(
        name
        for name in baseline.keys() & candidate.keys()
        if baseline[name] != candidate[name]
    )
    print(json.dumps({"added": added, "removed": removed, "changed": changed}, indent=2))
    return int(bool(added or removed or changed) and args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
