"""Turn the saved Firecrawl scrape into workshop-03/data/largest_companies.csv.

Input:  workshop-03/data/largest_companies_scrape.json (the firecrawl_scrape
        result for the Wikipedia page "List of largest companies in the
        United States by revenue", copied as returned).
Output: workshop-03/data/largest_companies.csv, the page's first table
        (largest public companies).

Cell values are kept as the page shows them. Only markdown markup is
removed: links become their visible text, and the up/down arrow images in
"Revenue growth" become their alt text ("Increase"/"Decrease") in a
separate growth_direction column. The page shows an arrow next to each
growth value, and negative values also carry a minus sign (for example,
Kroger at -1.9%).

Run from the repo root:  python workshop-03/pulls/largest_companies.py
"""
import csv
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SRC = DATA / "largest_companies_scrape.json"
OUT = DATA / "largest_companies.csv"

IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
LINK = re.compile(r"\[((?:\\\]|[^\]])*)\]\((?:[^()]|\([^)]*\))*\)")


def clean(cell):
    cell = LINK.sub(r"\1", cell)
    cell = cell.replace("\\[", "[").replace("\\]", "]").replace("<br>", " ")
    return re.sub(r"\s+", " ", cell).strip()


def split_row(line):
    return [c for c in line.strip().strip("|").split("|")]


def main():
    markdown = json.loads(SRC.read_text(encoding="utf-8"))["markdown"]
    lines = markdown.split("\n")

    start = next(i for i, l in enumerate(lines) if l.startswith("|"))
    table = []
    for line in lines[start:]:
        if not line.startswith("|"):
            break
        table.append(line)

    header = [clean(c) for c in split_row(table[0])]
    growth_col = header.index("Revenue growth")
    out_header = header[: growth_col + 1] + ["growth_direction"] + header[growth_col + 1 :]

    rows = []
    for line in table[2:]:  # skip header and the --- separator
        cells = split_row(line)
        growth = cells[growth_col]
        alts = IMAGE.findall(growth)
        direction = alts[0] if alts else ""
        cells[growth_col] = IMAGE.sub("", growth)
        cells = [clean(c) for c in cells]
        rows.append(cells[: growth_col + 1] + [direction] + cells[growth_col + 1 :])

    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(out_header)
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
