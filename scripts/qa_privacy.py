"""Fail-closed checks for private data in public outputs and reachable Git history."""
from pathlib import Path, PurePosixPath
import argparse
import re
import subprocess

CONTACT = re.compile(
    r"\b[\w.+%-]+@[\w.-]+\.[A-Za-z]{2,}\b|(?<!\w)\+\d[\d ()-]{7,}\d"
    r"|\b[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]\b"
    r"|PRIVATEPHONEFIXTURE|private-fixture@example\.invalid", re.I
)
PRIVATE_LABEL = re.compile(
    r"\b(?:date of birth|place of birth|tax code|codice fiscale|data di nascita"
    r"|home address|residential address)\s*:", re.I
)
LOCAL_PATH = re.compile(r"(?:/home/|/Users/|[A-Za-z]:\\Users\\|/mnt/data/)", re.I)
SECRET = re.compile(
    rb"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"
    rb"|gh[pousr]_[A-Za-z0-9]{30,}"
    rb"|github_pat_[A-Za-z0-9_]{40,}"
    rb"|AKIA[A-Z0-9]{16}"
)
PUBLIC_PDF = "documents/Simone_Bifani_CV.pdf"


def private_path(value):
    path = PurePosixPath(value.lower())
    name = path.name
    return (
        name == "personal.local.tex"
        or (name.startswith("personal.") and name.endswith(".local.tex"))
        or ("private" in name and name.endswith(".pdf"))
        or name in {".env", ".netrc", "id_rsa", "id_ed25519", "credentials.json"}
        or (name.startswith(".env.") and name not in {".env.example", ".env.template"})
        or path.suffix in {".p12", ".pfx", ".key"}
        or path.parts[:2] == ("cv", "build")
    )


def check_sensitive(text):
    if CONTACT.search(text) or PRIVATE_LABEL.search(text) or LOCAL_PATH.search(text):
        raise ValueError("Possible private information in public document")


def check_tree(root):
    pdfs = []
    for path in root.rglob("*"):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink() or private_path(relative):
            raise ValueError("Unexpected private path or symlink in public output")
        if not path.is_file():
            continue
        with path.open("rb") as stream:
            prefix = stream.read(5)
        if path.suffix.lower() == ".pdf" or prefix == b"%PDF-":
            pdfs.append(relative)
        if path.suffix.lower() in {".html", ".xml", ".json", ".txt", ".css", ".js", ".svg"}:
            if SECRET.search(path.read_bytes()):
                raise ValueError("Possible secret in public output")
    if pdfs != [PUBLIC_PDF]:
        raise ValueError("Publication must contain exactly the expected public PDF")


def git(*args):
    return subprocess.check_output(["git", *args])


def audit_history():
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("History audit requires a full clone")
    # Include all locally fetched refs, not only the checked-out branch.
    objects = git("rev-list", "--objects", "--all").splitlines()
    findings = set()
    seen = set()
    for entry in objects:
        oid, _, path = entry.partition(b" ")
        if path and private_path(path.decode("utf-8", errors="replace")):
            findings.add((oid, "private filename"))
        if oid in seen:
            continue
        seen.add(oid)
    # Inspect every reachable blob, including historic versions; never print values.
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as process:
        for oid in sorted(seen):
            process.stdin.write(oid + b"\n")
            process.stdin.flush()
            header = process.stdout.readline().split()
            if len(header) != 3:
                raise ValueError("Could not inspect a reachable Git object")
            size = int(header[2])
            remaining = size
            tail = b""
            while remaining:
                chunk = process.stdout.read(min(remaining, 1024 * 1024))
                if not chunk:
                    raise ValueError("Incomplete Git object")
                remaining -= len(chunk)
                if header[1] == b"blob" and SECRET.search(tail + chunk):
                    findings.add((oid, "possible credential"))
                tail = chunk[-512:]
            if process.stdout.read(1) != b"\n":
                raise ValueError("Invalid Git object framing")
        process.stdin.close()
        if process.wait():
            raise ValueError("Git history inspection failed")
    for oid, category in sorted(findings):
        print(f"Review object {oid.decode()[:12]}: {category}")
    if findings:
        raise ValueError(f"History audit found {len(findings)} potential exposures")
    print(f"History audit: {len(seen)} reachable objects, no matching exposures")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", required=True)
    parser.parse_args()
    audit_history()


if __name__ == "__main__":
    main()
