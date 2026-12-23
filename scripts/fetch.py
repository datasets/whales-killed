"""Download Our World in Data's copy of the International Whaling Commission (IWC) catch table into archive/.
    python3 scripts/fetch.py        (needs pyarrow, to read OWID's feather file: pip install pyarrow)

The IWC's own site answers scripts with 403, so it is not asked. Writes:
  archive/iwc-catches.csv     OWID's table by country, year and type of catch, every column, unchanged
  archive/whale-catch.csv     the file behind OWID's chart, used only as a check
  archive/sources.json        URLs, bytes, sha256 and date
archive/rocha-2014-tables.csv (1900-1999, from the paper) never changes and is not touched; see extract_paper.py.
"""
import csv, datetime, hashlib, io, json, pathlib, re, time, urllib.request

import pyarrow.feather as feather

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
CHART = "https://ourworldindata.org/grapher/whale-catch"
TABLE = "https://catalog.ourworldindata.org/garden/iwc/{}/whaling_total_catches/whaling_total_catches_type.feather"


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


chart = get(CHART + ".csv")
if not chart.startswith(b"Entity,Code,Year,"):
    raise SystemExit("fetch: the chart file is not the CSV we expect")
# the chart's metadata names the release of OWID's tables it was made from; the IWC table has the same date
meta = json.loads(get(CHART + ".metadata.json"))
full = json.loads(get(meta["columns"]["Total number of whales caught annually"]["fullMetadata"]))
release = re.search(r"/(\d{4}-\d{2}-\d{2})/long_run_whaling/", full["catalogPath"])
if not release:
    raise SystemExit(f"fetch: no release date in {full['catalogPath']}")
url = TABLE.format(release[1])
raw = get(url)
table = feather.read_table(io.BytesIO(raw))
rows = sorted(table.to_pylist(), key=lambda r: (r["country"], r["year"], r["type"]))
text = io.StringIO()
w = csv.DictWriter(text, table.schema.names, lineterminator="\n")
w.writeheader()
w.writerows(rows)
(ARCHIVE / "iwc-catches.csv").write_text(text.getvalue(), encoding="utf-8")
(ARCHIVE / "whale-catch.csv").write_bytes(chart)

sources = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": [
    {"name": "iwc-catches.csv", "url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
     "note": "bytes and sha256 are of OWID's feather file, saved here as CSV", "rows": len(rows)},
    {"name": "whale-catch.csv", "url": CHART + ".csv", "bytes": len(chart), "sha256": hashlib.sha256(chart).hexdigest()},
    {"name": "rocha-2014-tables.csv", "url": "https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/MFR/mfr764/mfr7643.pdf",
     "bytes": 193921, "sha256": "f1dc047bdaea9765544ee0f2cbc393f50220e37524138532fef4ea9f88d0e8cb", "retrieved": "2026-12-23",
     "note": "bytes and sha256 are of the PDF, which is not kept; the CSV holds its Tables 4 and 5"}]}
(ARCHIVE / "sources.json").write_text(json.dumps(sources, indent=2) + "\n")
print(f"release {release[1]}: {len(rows)} rows, {min(r['year'] for r in rows)}-{max(r['year'] for r in rows)}")
