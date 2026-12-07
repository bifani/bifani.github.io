"""Render the public CV and report geometry and accessibility indicators."""
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


def run(*args):
    return subprocess.check_output(args, text=True)


def main():
    pdf = Path("hugo/public/documents/Simone_Bifani_CV.pdf")
    out = Path("pdf-qa-report")
    out.mkdir(exist_ok=True)
    subprocess.run(["pdftoppm", "-r", "144", "-png", str(pdf), str(out / "page")],
                   check=True)
    xml = ET.fromstring(run("pdftotext", "-bbox", str(pdf), "-"))
    pages = []
    for index, page in enumerate(xml.findall(".//{*}page"), 1):
        width, height = float(page.attrib["width"]), float(page.attrib["height"])
        words = page.findall(".//{*}word")
        outside = sum(
            float(word.attrib["xMin"]) < -0.5
            or float(word.attrib["yMin"]) < -0.5
            or float(word.attrib["xMax"]) > width + 0.5
            or float(word.attrib["yMax"]) > height + 0.5
            for word in words
        )
        image = out / f"page-{index}.png"
        pages.append({"page": index, "width_pt": width, "height_pt": height,
                      "words": len(words), "outside_page": outside,
                      "render_sha256": hashlib.sha256(image.read_bytes()).hexdigest()})
    info = run("pdfinfo", str(pdf))
    report = {"pages": pages, "pdfinfo": info,
              "fonts": run("pdffonts", str(pdf)),
              "accessibility": "Diagnostic only; no PDF/UA conformance claim."}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    if len(pages) != 3 or any(not p["words"] or p["outside_page"] for p in pages):
        raise ValueError("Unexpected page count, empty text page or out-of-page text")


if __name__ == "__main__":
    main()
