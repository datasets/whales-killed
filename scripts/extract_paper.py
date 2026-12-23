"""One-off: turn Tables 4 and 5 of Rocha, Clapham and Ivashchenko (2014) into archive/rocha-2014-tables.csv.
    python3 scripts/extract_paper.py rocha.pdf        (needs pdftotext; the paper is finished, so this is not part of the refresh)

The PDF: https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/MFR/mfr764/mfr7643.pdf
Every species row is checked against the paper's own decade total, and every year against its printed yearly total.
"""
import csv, pathlib, re, subprocess, sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "archive" / "rocha-2014-tables.csv"
SPECIES = ["Blue", "Fin", "Sperm", "Humpback", "Sei", "Bryde’s", "Minke", "Gray", "Right", "Unspecified"]
text = subprocess.run(["pdftotext", "-layout", sys.argv[1], "-"], capture_output=True, text=True, check=True).stdout
lines = text.split("\n")
starts = [i for i, l in enumerate(lines) if re.match(r"\s*Table [45]\.—", l)]
hemi, years, rows, seen, totals = None, [], [], {}, {}
for l in lines[starts[0]:]:
    if re.match(r"\s*Table 4\.—", l):
        hemi = "north"
    if re.match(r"\s*Table 5\.—", l):
        hemi = "south"
    head = [t for t in l.split() if re.fullmatch(r"\d{4}(-\d{4})?", t)]
    if len(head) >= 11 and "Total" in l:
        years = head
        continue
    if re.search(r"Soviet numbers for right|1900-1919\s+1920-1939|1900-\s+1920-", l):
        years = []
    if not years:
        continue
    m = re.match(r"\s*(Blue|Fin|Sperm|Humpback|Sei|Bryde’s|Minke|Gray|Right|Unspecified(?:/Other)?|Totals?)?\s+?((?:[\d,]+\s*)+)$", l)
    if not m:
        continue
    nums = [int(n.replace(",", "")) for n in m[2].split()]
    name = (m[1] or "Total").replace("/Other", "").replace("Totals", "Total")
    cols = years + ["running total"]
    if len(nums) != len(cols):
        raise SystemExit(f"{hemi} {years[0]} {name}: {len(nums)} numbers for {len(cols)} columns")
    for c, n in zip(cols, nums):
        if name == "Total":
            totals[hemi, c] = n
        elif re.fullmatch(r"\d{4}", c):
            seen[hemi, name, int(c)] = n
        elif "-" in c:
            a, b = map(int, c.split("-"))
            s = sum(seen[hemi, name, y] for y in range(a, b + 1))
            if s != n:
                print(f"note: {hemi} {name} {c}: years add to {s}, paper prints {n}")
for h in ("north", "south"):
    sp = [s for s in SPECIES if (h, s, 1900) in seen]
    for y in range(1900, 2000):
        for s in sp:
            rows.append([h, s.replace("’", "'"), y, seen[h, s, y]])
        t = sum(seen[h, s, y] for s in sp)
        if t != totals[h, str(y)]:
            print(f"note: {h} {y}: species add to {t}, paper prints {totals[h, str(y)]}")
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["hemisphere", "species", "year", "whales"])
    w.writerows(rows)
print(len(rows), "rows")
