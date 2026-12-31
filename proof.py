"""Build and inspect a private proof, never a submission. No network calls."""
from pathlib import Path
import csv
import re
import sys
from html import escape
from io import BytesIO

import fitz
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parent / "draft"
# The first draft's two files, used only by this module's own build(); final_build.py does not need them.
TEXT = (ROOT/"paper.md").read_text(encoding="utf8") if (ROOT/"paper.md").exists() else ""
TTL = (ROOT/"chronos.ttl").read_text(encoding="utf8") if (ROOT/"chronos.ttl").exists() else ""
INK, SEA, PALE = "#142D40", "#006561", "#EAF3F2"
LEFT, WIDTH = 46, 520
TITLES = ["The question", "Evidence at each cutoff", "Decision trace", "Static comparison",
          "Independent support", "Committee action", "Representation", "Corrections",
          "Proposed pilot", "References"]
STARTS = ["# CHRONOS", "## Worked example", "### 3.", "### 5.", "### 6.",
          "### 7.", "### 8.", "**One import.", "### 9.", "## References"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit_sources(text=TEXT, ttl=TTL, reference_count=15):
    body, refs = text.split("## References")
    ids = [int(n) for n in re.findall(r"^(\d+)\. ", refs, re.M)]
    cited = set()
    for entry in re.findall(r"\[([\d ,–-]+)\]", body):
        for item in entry.split(","):
            a, *b = re.split("–|-", item.strip())
            cited.update(range(int(a), int(b[0] if b else a) + 1))
    require(ids == list(range(1, reference_count+1)) and cited == set(ids), "citation numbering")
    sources = re.findall(r"<http://purl.org/dc/terms/source>\s+<(https?://[^>]+)>", ttl)
    links = re.findall(r"\]\((https?://[^)]+)\)", refs)
    require(sources and set(sources) <= set(links), "ontology source missing from paper")
    require(len(ttl.encode()) <= 3_000_000, "ontology size")
    print(len(ids), "references,", len(links), "links,", len(sources), "source statements,",
          len(ttl.encode()), "Turtle bytes")
    with (ROOT.parent/"replay_results.csv").open(encoding="utf8") as stream:
        data = list(csv.DictReader(stream))
    require(len(data) == 12 and len({(r["cutoff"], r["entry"]) for r in data}) == 12,
            "unexpected replay sample")
    for key, count in (("dated", 12), ("static", 9)):
        require(sum(r[key] == r["expected"] for r in data) == count, "replay totals")
        require(f"{count} of 12" in body, "paper does not state replay score")
    return links


def para(raw, size=11.5, leading=15, bold=False, color=INK):
    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(raw, quote=False))
    safe = re.sub(r"\[([^]]+)\]\((https?://[^)]+)\)",
                  r'<link color="#005C69" href="\2"><u>\1</u></link>', safe)
    return Paragraph(safe, ParagraphStyle("body", fontName="Helvetica-Bold" if bold else "Helvetica",
                     fontSize=size, leading=leading, textColor=colors.HexColor(color),
                     splitLongWords=False))


def grid(block):
    rows = [[v.strip() for v in s.strip("|").split("|")] for s in block.splitlines()]
    del rows[1]
    widths = {"History": [110,205,205], "August 2020": [113,185,222], "Date": [92, 245, 183], "End of day": [85,230,205], "Cutoffs": [200,115,107,98],
              "What the file contains": [315,205], "Item": [110,205,205],
              "Input": [105,195,220], "File available through": [158,215,147]}[rows[0][0]]
    cells = [[para(v, 12.75, 15, i == 0, "#FFFFFF" if i == 0 else INK)
              for v in row] for i,row in enumerate(rows)]
    return Table(cells, colWidths=widths, style=TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor(SEA)),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor(PALE), colors.HexColor("#F6F9FA")]),
        ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5)]))


def build(text=TEXT, edition=None, titles=None):
    buf = BytesIO()
    c = Canvas(buf, pagesize=(612,792), invariant=1)
    c.setTitle("CHRONOS | Which part of a drug warning changed? | Private review")
    starts = [text.index(marker) for marker in STARTS] + [len(text)]
    require(starts == sorted(starts) and starts[0] == 0, "section order")
    for n,(a,b) in enumerate(zip(starts, starts[1:]), 1):
        c.setFillColor(colors.HexColor(SEA))
        c.setFont("Helvetica-Bold", 11.5)
        c.drawString(LEFT, 749, "CHRONOS    /    " + (titles or TITLES)[n-1].upper())
        c.drawRightString(566, 749, f"{n:02d}    /    10")
        c.setStrokeColor(colors.HexColor(SEA))
        c.line(LEFT, 738, 566, 738)
        c.setFont("Helvetica", 12)
        c.drawString(LEFT, 32, "Private review copy     /     Phase 1")
        c.drawRightString(566, 32, edition or "Historical evidence replay")
        blocks = text[a:b].strip().split("\n\n")
        if n == 8:
            blocks.insert(0, "### Importing and correcting a notice")
        if n == 10:
            blocks = [blocks[0]] + blocks[1].splitlines()
        y = 722
        for block in blocks:
            if block.startswith("<!--"):
                continue
            if block.startswith("```sparql\n"):
                from reportlab.platypus import Preformatted
                require(block.endswith("\n```"), "incomplete query")
                ob = Preformatted(block[10:-4], ParagraphStyle(
                    "query",fontName="Courier",fontSize=11.5,leading=15,
                    textColor=colors.HexColor(SEA)))
            elif block.startswith("#"):
                title = block.lstrip("# ").split(" | ")[-1]
                size = 24 if n == 1 else 16 if y == 722 else 14
                ob = para(title, size, size+4, True, SEA if y < 722 else INK)
            elif block.startswith("|"):
                ob = grid(block)
            elif n == 1:
                ob = para(block, 13, 18)
            elif n == 10:
                ob = para(block, 12.3, 15)
            else:
                ob = para(block, 12.3, 15 if n != 2 else 14)
            _, height = ob.wrap(WIDTH, 720)
            y -= height
            ob.drawOn(c, LEFT, y)
            y -= 7 if n in (2,10) else 11
        print(n, "bottom", round(y))
        require(y >= 43, f"page {n} overflow")
        c.showPage()
    c.save()
    return buf.getvalue()


def inspect(data, links):
    pdf = fitz.open(stream=data, filetype="pdf")
    require(len(pdf) == 10 and "References" in pdf[-1].get_text(), "page plan")
    found = {link.get("uri") for p in pdf for link in p.get_links()}
    require(set(links) <= found, "missing link annotations")
    sizes, density = [], []
    for page in pdf:
        baselines = set()
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                spans = line["spans"]
                baselines.add(round(spans[0]["origin"][1], 1))
                sizes.extend(s["size"] for s in spans)
                x, y, end, bottom = line["bbox"]
                require(x >= 44 and end <= 568 and y > 22 and bottom < 770, "text out of bounds")
                text = "".join(s["text"] for s in spans)
                if end - x >= 72:
                    density.append(len(text)*72/(end-x))
        require(all(sum(y <= v < y+72 for v in baselines) <= 6 for y in baselines),
                f"vertical density on page {page.number + 1}")
    print("Minimum type", min(sizes), "pt. Maximum mean density on lines >= 1 inch",
          round(max(density), 2), "characters/in")
    require(min(sizes) >= 11 and max(density) <= 15, "typography check")


if __name__ == "__main__":
    urls = audit_sources()
    data = build()
    inspect(data, urls)
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open("xb") as out:
            out.write(data)
