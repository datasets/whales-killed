"""Build data/*.csv.   python3 scripts/build.py        (standard library only)

world.csv          whales killed in each year since 1900, all species together
world-species.csv  the same by species
countries.csv      whales killed by each country in each year since 1986, by type of whaling
catches.csv        the detail behind it: country, year, type of whaling and species
species.csv        one row per species: totals, peak year and newest year

1900-1985 comes from the paper by Rocha, Clapham and Ivashchenko (industrial whaling only); from 1986 on it is
the International Whaling Commission's table, by way of Our World in Data, which also has subsistence hunts.
The build stops if columns, countries, species or types of catch change, if a year is missing or a key repeats, if a
total is not the sum of its species, if the two sources stop agreeing where they overlap (1986-1999), or if
OWID's own chart file disagrees.
"""
import csv, pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST, SWITCH = 1900, 1986
# species here -> columns in the IWC table
SPECIES = {
    "Blue": ["blue_whales_caught", "pygmy_blue_whales_caught"], "Fin": ["fin_whales_caught"],
    "Sperm": ["sperm_whales_caught"], "Humpback": ["humpback_whales_caught"], "Sei": ["sei_whales_caught"],
    "Bryde's": ["brydes_whales_caught"], "Minke": ["common_minke_whales_caught", "antarctic_minke_whales_caught"],
    "Gray": ["gray_whales_caught"], "Bowhead": ["bowhead_whales_caught"], "Right": ["right_whales_caught"],
    "Unspecified": ["unspecified_large_whales_caught"]}
HEADER = {"country", "year", "type", "total_whales_caught"} | {c for v in SPECIES.values() for c in v}
CHART = {"Blue": "Blue whales", "Fin": "Fin whales", "Sperm": "Sperm whales", "Humpback": "Humpback whales", "Sei": "Sei whales",
         "Bryde's": "Bryde's whales", "Minke": "Minke whales", "Gray": "Gray whales", "Right": "Right whales"}
TYPES = {"Commercial catches": "commercial", "Commercial under objection": "commercial",
         "Commercial under reservation": "commercial", "Aboriginal subsistence catches": "aboriginal subsistence",
         "Special permit catches": "special permit", "S*": "special permit", "Illegal catches": "illegal", "U": "unclassified"}
ORDER = ["commercial", "aboriginal subsistence", "special permit", "illegal", "unclassified"]
COUNTRIES = {"Canada": ("Canada", "CAN"), "Denmark": ("Greenland (Denmark)", "GRL"), "Iceland": ("Iceland", "ISL"),
             "Indonesia": ("Indonesia", "IDN"), "Japan": ("Japan", "JPN"), "Norway": ("Norway", "NOR"),
             "Portugal": ("Portugal", "PRT"), "Russia": ("Russia", "RUS"),
             "Saint Vincent and the Grenadines": ("Saint Vincent and the Grenadines", "VCT"),
             "South Korea": ("South Korea", "KOR"), "USSR": ("USSR", ""), "United States": ("United States", "USA")}
# Soviet North Pacific catches the paper knows only as a sum for 1948-79 (its Table 4, "Addl Soviet")
UNDATED = {"Sperm": 5600, "Bryde's": 3466, "Minke": 689, "Gray": 149, "Right": 765, "Unspecified": 145}
CENTURY = {"Blue": 379185, "Fin": 874068, "Sperm": 761523, "Humpback": 249433, "Sei": 291540, "Bryde's": 21962,
           "Minke": 283905, "Right": 5560, "Gray": 3350, "Unspecified": 23568}  # the paper's Table 1, 1900-1999


def stop(msg):
    raise SystemExit(f"build: {msg}")


def read(name):
    with open(ROOT / "archive" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, head, rows, key):
    keys = [tuple(r[:key]) for r in rows]
    if len(set(keys)) != len(keys):
        stop(f"{name}: repeated key")
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    print(name, len(rows))


# 1. the paper
paper = defaultdict(dict)  # (year, species) -> hemisphere -> whales
for r in read("rocha-2014-tables.csv"):
    paper[int(r["year"]), r["species"]][r["hemisphere"]] = int(r["whales"])
if len(paper) != 1000 or any(set(v) != {"north", "south"} for k, v in paper.items() if k[1] != "Gray"):
    stop(f"the paper's tables are incomplete: {len(paper)}")
for s, total in CENTURY.items():
    got = sum(sum(paper[y, s].values()) for y in range(1900, 2000)) + UNDATED.get(s, 0)
    if got != total:
        stop(f"paper, {s}: years add to {got}, Table 1 has {total}")

# 2. the IWC table
iwc = read("iwc-catches.csv")
if set(iwc[0]) != HEADER:
    stop(f"columns changed: {set(iwc[0]) ^ HEADER}")
catches, listed, newest = defaultdict(int), set(), 0
for r in iwc:
    y, kind = int(r["year"]), r["type"]
    if r["country"] not in COUNTRIES:
        stop(f"new country {r['country']}")
    if kind != "No catch" and kind not in TYPES:
        stop(f"new type of catch {kind}")
    n = {s: sum(int(r[c]) for c in cols) for s, cols in SPECIES.items()}
    if sum(n.values()) != int(r["total_whales_caught"]) or min(n.values()) < 0:
        stop(f"species do not add up: {r}")
    if kind == "No catch" and sum(n.values()):
        stop(f"whales in a no-catch row: {r}")
    newest = max(newest, y)
    if y < SWITCH:  # 1985 has only the 1985/86 Antarctic season; the paper has the whole year
        continue
    c = COUNTRIES[r["country"]][0]
    listed.add((c, y))
    if kind != "No catch":
        for s, v in n.items():
            catches[c, y, TYPES[kind], s] += v
world = defaultdict(int)
for (c, y, k, s), v in catches.items():
    world[y, s] += v
years = range(FIRST, newest + 1)
if {y for y, _ in world} != set(range(SWITCH, newest + 1)):
    stop("a year is missing from the IWC table")

# 3. where they overlap, the paper has industrial whaling only: compare with everything but subsistence and later finds
for y in range(SWITCH, 2000):
    for s in CENTURY:
        a = sum(paper[y, s].values())
        b = sum(v for (c, yy, k, ss), v in catches.items() if yy == y and ss == s and k in ("commercial", "special permit"))
        if a != b:
            print(f"note: {y} {s}: paper {a}, IWC commercial and special permit {b}")
            if abs(a - b) > 60:
                stop("the two sources disagree")

# 4. OWID's chart file
for r in read("whale-catch.csv"):
    if r["Entity"] != "World":
        continue
    y = int(r["Year"])
    if y == 1985:  # incomplete there: see the README
        continue
    for s, col in CHART.items():
        mine = world[y, s] if y >= SWITCH else sum(paper[y, s].values())
        if mine != int(r[col]):
            stop(f"OWID's chart has {r[col]} {s} in {y}, we have {mine}")

# 5. write
PAPER, IWC = "industrial whaling", "all reported whaling"
species_rows, world_rows = [], []
for y in years:
    old = y < SWITCH
    t = [0, 0, 0]
    for s in SPECIES:
        if old and s == "Bowhead":
            continue  # hunted for subsistence only, and the paper leaves that out
        if old:
            n, z = paper[y, s]["north"], paper[y, s].get("south", 0)
            row = [y, s, n + z, n, z, PAPER]
        else:
            row = [y, s, world[y, s], "", "", IWC]
        species_rows.append(row)
        t = [t[0] + row[2], t[1] + (row[3] or 0), t[2] + (row[4] or 0)]
    world_rows.append([y, t[0], t[1] if old else "", t[2] if old else "", PAPER if old else IWC])
write("world.csv", ["year", "whales_killed", "northern_hemisphere", "southern_hemisphere", "coverage"], world_rows, 1)
write("world-species.csv", ["year", "species", "whales_killed", "northern_hemisphere", "southern_hemisphere", "coverage"], species_rows, 2)

iso = {n: i for n, i in COUNTRIES.values()}
rows = []
for c, y in sorted(listed):
    by = [sum(catches.get((c, y, k, s), 0) for s in SPECIES) for k in ORDER]
    rows.append([c, y, iso[c], sum(by)] + by)
write("countries.csv", ["country", "year", "iso3", "whales_killed"] + [k.replace(" ", "_") for k in ORDER], rows, 2)
if sum(r[3] for r in rows) != sum(r[1] for r in world_rows if r[0] >= SWITCH):
    stop("countries do not add up to the world")
order = list(SPECIES)
write("catches.csv", ["country", "year", "type", "species", "whales_killed"],
      [[c, y, k, s, v] for (c, y, k, s), v in sorted(catches.items(), key=lambda i: (i[0][0], i[0][1], ORDER.index(i[0][2]), order.index(i[0][3]))) if v], 4)

rows = []
for s in SPECIES:
    v = {r[0]: r[2] for r in species_rows if r[1] == s}
    peak = max(v, key=lambda y: v[y])
    old = sum(n for y, n in v.items() if y < SWITCH) + UNDATED.get(s, 0) if s != "Bowhead" else ""
    new = sum(n for y, n in v.items() if y >= SWITCH)
    # no peak for gray and bowhead whales: most were killed in subsistence hunts, which are missing before 1986
    has_peak = s not in ("Unspecified", "Gray", "Bowhead")
    rows.append([s, (old or 0) + new, old, new, peak if has_peak else "", v[peak] if has_peak else "",
                 max(y for y in v if v[y]), v[newest]])
rows.sort(key=lambda r: (r[0] == "Unspecified", -r[1]))
write("species.csv", ["species", "whales_killed_since_1900", "killed_1900_to_1985", "killed_since_1986", "peak_year", "killed_in_peak_year",
                      "last_year_killed", "killed_in_newest_year"], rows, 1)
