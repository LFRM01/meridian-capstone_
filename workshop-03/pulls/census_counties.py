"""Pull total population and median household income for every California
county from the most recent ACS 5-year dataset (Census Data API).

Reads CENSUS_API_KEY from .env at the repo root. Writes
workshop-03/data/census_counties.csv. Prints the request address with the
key replaced by KEY; never prints the key or the data rows.
"""

import csv
import datetime
import os
import sys
from pathlib import Path
from urllib.parse import unquote

import requests
from dotenv import load_dotenv

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "workshop-03" / "data" / "census_counties.csv"

VARIABLES = {
    "B01003_001E": "total_population",
    "B19013_001E": "median_household_income",
}
STATE_FIPS = "06"  # California
BASE = "https://api.census.gov/data/{year}/acs/acs5"


def latest_acs5_year(session):
    """Return the newest year whose ACS 5-year endpoint exists."""
    this_year = datetime.date.today().year
    for year in range(this_year, this_year - 6, -1):
        r = session.get(BASE.format(year=year) + "/variables/B01003_001E.json", timeout=30)
        if r.status_code == 200:
            return year
    sys.exit("No ACS 5-year dataset found in the last six years.")


def main():
    load_dotenv(REPO / ".env")
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        sys.exit("CENSUS_API_KEY is not set in .env")

    session = requests.Session()
    year = latest_acs5_year(session)

    url = BASE.format(year=year)
    params = {
        "get": "NAME," + ",".join(VARIABLES),
        "for": "county:*",
        "in": f"state:{STATE_FIPS}",
        "key": key,
    }
    r = session.get(url, params=params, timeout=60)

    shown = unquote(r.url).replace(key, "KEY")
    print("Request:", shown)
    print("HTTP status:", r.status_code)
    if r.status_code != 200:
        sys.exit("Request failed: " + r.text.replace(key, "KEY")[:500])

    rows = r.json()
    header, data = rows[0], rows[1:]
    if not data:
        sys.exit("The API returned no data rows.")

    idx = {name: header.index(name) for name in header}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["year", "state_fips", "county_fips", "county_name", *VARIABLES.values()])
        for row in data:
            w.writerow([
                year,
                row[idx["state"]],
                row[idx["county"]],
                row[idx["NAME"]],
                *(row[idx[v]] for v in VARIABLES),
            ])

    print(f"Dataset: ACS 5-year {year} ({year - 4}-{year})")
    print(f"Wrote {len(data)} rows to {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
