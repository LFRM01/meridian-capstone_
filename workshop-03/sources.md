# Sources

## Think first

Fill in each blank yourself, in plain words, before you look at the
request. Your agent leaves this section alone.

Section 2, the Census API. The request must name:

- the dataset and year: ACS (American Community Survey) 5-year, 2024
- the fields: Total population and median household income
- the places: All of the Californian counties (58)
- who is asking: me, identified by my census API key

Section 3, the USAFacts connector. You expect the request to name:

- the source: Bureau of Labor Statistics (BLS), U.S. Department of Labor.
- the places: California and the United States.
- the years: November 2024 to October 2026 (last 24 months)

## Template

Leave this template as it is. Each source note is a copy of it, added
under "Source notes".

1. Which method did the pull use?
2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
3. Why did this method fit this data?
4. Did the rows pass through your agent on the way to the file?
5. What did you compare to check the data, and what were the two values?

## Source notes

### Census API — California county population and income

1. Which method did the pull use?

   The Census Data API, called from a Python script
   (`workshop-03/pulls/census_counties.py`) run in the `.venv` virtual
   environment. The packages are listed in `workshop-03/requirements.txt`.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: U.S. Census Bureau, American Community Survey (ACS) 5-year
     estimates, 2024 dataset (covers 2020–2024). Fields: `B01003_001E`
     (total population) and `B19013_001E` (median household income),
     for all 58 counties in California (state FIPS 06).
   - URL: https://api.census.gov/data/2024/acs/acs5
   - Date pulled: 2026-12-01
   - Exact request (key replaced by KEY):

     ```
     https://api.census.gov/data/2024/acs/acs5?get=NAME,B01003_001E,B19013_001E&for=county:*&in=state:06&key=KEY
     ```

     To repeat it, run `.venv/Scripts/python workshop-03/pulls/census_counties.py`.
     It reads the key from `.env`. The script uses the newest ACS
     5-year year available on the day it runs, so a later run may pick
     a newer year than 2024. To get exactly this pull, use the address
     above.
   - Output: `workshop-03/data/census_counties.csv` (58 rows).
   - Key check (2026-12-02): `workshop-03/pulls/check_key.py` searched for the exact `CENSUS_API_KEY` value in the 28 files Git would commit, in every file in all 19 commits, and in all 19 commit messages, and found it nowhere; `.env` is ignored by `.gitignore` line 17 and has never been committed.

3. Why did this method fit this data?

The API fit this data because the U.S. Census Bureau is the producer of this data, and its API gave us the data in a structured way with rows and columns. It is repeatable: the script and the exact request are saved, so anyone can run the same pull again. The key is that one request brings all of them at the same time; without the API, we would have to search the 58 counties one by one.

4. Did the rows pass through your agent on the way to the file?

No, the rows did not pass through my agent. The script requested the data from the API and wrote it straight to the CSV, and Claude Code never saw the values.
This matters for privacy because if it were client data, sending it through the agent could create a risk of a privacy breach; this avoids any concerns.
It also matters for reliability because the agent could not change, invent, or mistype any values, so the CSV holds 
exactly what the Census returned.

5. What did you compare to check the data, and what were the two values?

I compared the median household income for Los Angeles County in my CSV against table B19013 on data.census.gov (2024 ACS 5-Year Estimates). The two values were 90,112 in my CSV and 90,112 on data.census.gov, so they match. I also checked the entire income column for negative values or missing values and found none, and confirmed the CSV has 58 rows.

### USAFacts connector — California and U.S. monthly unemployment rate

1. Which method did the pull use?

   The USAFacts connector (MCP server), using its `bls` source, called by
   Claude Code. No web search and no script. Claude Code wrote the rows it
   received to the CSV.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: publisher "U.S. Bureau of Labor Statistics", as the connector
     gives it. Two series, both monthly and seasonally adjusted:
     - `LASST060000000000003`, "Unemployment Rate: California (S)", from
       Local Area Unemployment Statistics (LAUS).
     - `LNS14000000`, "(Seas) Unemployment Rate" (U-3, age 16 and over),
       from the Current Population Survey (CPS).

     The two series come from different BLS programs, so they are not one
     consistent series.
   - URL (the citation's `public_url`):
     https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LASST060000000000003&series_id=LNS14000000&years_option=specific_years&from_year=2024&to_year=2026
   - Date pulled: 2026-12-02, the citation's `date_accessed`. The local
     date was 2026-12-01, so the connector seems to record the date in UTC.
   - Exact request: these connector tool calls, in order.
     1. `get_source` with `source_id: "bls"`. This returned the BLS guide,
        whose "Key series IDs" table gives `LNS14000000` for the U.S. rate.
        This call happened in the session before the pull.
     2. `get_source_tools` with `source_id: "bls"`,
        `tools: ["searchSeries", "resolveSeries", "getSeriesData", "listSeriesDimensions"]`.
     3. `call_source_tool` with `source_id: "bls"`, `tool_name: "searchSeries"`,
        `arguments: {"query": "unemployment rate California", "survey": "la", "limit": 25}`.
        This found `LASST060000000000003`.
     4. `call_source_tool` with `source_id: "bls"`, `tool_name: "getSeriesData"`,
        `arguments: {"seriesid": ["LASST060000000000003", "LNS14000000"], "startyear": "2024", "endyear": "2026", "catalog": true}`.

     Call 4 alone repeats the pull. It returns all of 2024 through 2026,
     and the CSV keeps November 2024 to October 2026.
   - Output: `workshop-03/data/usafacts_unemployment.csv`. 48 rows: 24 months
     for each geography. October 2025 has no value for either series. BLS
     returned "-" with the footnote "Data unavailable due to the 2025
     lapse in appropriations." October 2026 for California is marked
     Preliminary.
   - Disclaimer, as the connector gives it: "This product uses the Bureau
     of Labor Statistics (BLS) Data API but is not endorsed or certified
     by BLS. BLS.gov cannot vouch for the data or analyses derived from
     these data after the data have been retrieved from BLS.gov."

3. Why did this method fit this data?

The connector fit this data because we could see various sources with their publisher, so we chose BLS, the producer, and discarded FRED, which only republishes BLS data. There was no need to do programming.

4. Did the rows pass through your agent on the way to the file?

Yes, the rows passed through my agent. The connector returned the data to the agent, and the agent typed it into the CSV. This implies less security for privacy, because client data would pass through the model, and for reliability, because the agent could change values; for example, it removed a comma from a footnote and I had to ask it to restore it.

5. What did you compare to check the data, and what were the two values?

I compared the entire California column in my CSV against the BLS public page for series LASST060000000000003 on data.bls.gov. All 24 months match. For example, October 2026 was 5.0 in my CSV and 5.0 (P, preliminary) on the BLS page. The month without a value is October 2025: the BLS page shows -(X) and my CSV is empty, because the BLS did not publish data during the 2025 lapse in appropriations (the government shutdown).

### Firecrawl scrape — largest U.S. public companies by revenue

1. Which method did the pull use?

   Firecrawl's `firecrawl_scrape` tool, called by Claude Code, followed
   by a Python script (`workshop-03/pulls/largest_companies.py`). The
   scrape result was too large to show, so Firecrawl saved it to a file.
   That file was copied unchanged to
   `workshop-03/data/largest_companies_scrape.json`, and the script turns
   the copy into the CSV. No rows were retyped.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: Wikipedia, "List of largest companies in the United States
     by revenue". This pull uses the first table, "List of the largest
     public / publicly traded companies". The page says it lists "the 100
     largest companies by revenue in 2025 (mostly for fiscal year 2024),
     according to the Fortune 500 list."
   - URL: https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue
   - Date pulled: 2026-12-01. Firecrawl served a cached copy
     (`cacheState: "hit"`, `cachedAt: 2026-12-01T03:31:14.618Z`), not a
     live fetch. Scrape ID: `01a234ec-0dc9-7746-850f-50d8d365820a`.
     Credits used: 1.
   - Exact request: one Firecrawl call, then the script.
     1. `firecrawl_scrape` with
        `url: "https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue"`,
        `formats: ["markdown"]`, `onlyMainContent: true`,
        `objective: "Extract the table of the largest US public companies by revenue from a Wikipedia list page into a CSV."`.
        The call did not set `maxAge`, so Firecrawl used its default and
        served a cached copy.
     2. Copy the saved result to
        `workshop-03/data/largest_companies_scrape.json`.
     3. From the repo root, run `python workshop-03/pulls/largest_companies.py`.

     Wikipedia pages change, and Firecrawl may serve a cached copy, so a
     later scrape may not match this one. To force a live fetch, add
     `maxAge: 0`. To get exactly this pull, rerun step 3 on the saved
     copy.
   - Output: `workshop-03/data/largest_companies.csv`. 100 rows, ranks 1
     to 100. Columns: Rank, Name, Industry, Revenue (USD millions),
     Revenue growth, growth_direction, Employees, Headquarters. Values are
     kept as the page shows them, with commas in the numbers. The script
     removed only markdown: links became their visible text. The page
     shows revenue growth with an up or down arrow image next to each
     value, and negative values also carry a minus sign (for example,
     Kroger at -1.9%). The script put each arrow's alt text ("Increase"
     or "Decrease") in the added `growth_direction` column.

3. Why did this method fit this data?

Scraping fit this data because the table only exists on a web page. Wikipedia has no API or connector that returns this table as structured data (rows and columns), so Firecrawl had to read the page and extract the table.

4. Did the rows pass through your agent on the way to the file?

No, the rows did not pass through my agent. The result was saved to a file because it was too large to show, and a script turned it into the CSV. The agent did not retype or change the rows.

5. What did you compare to check the data, and what were the two values?

I compared Costco's revenue in my CSV against its 10-K on SEC EDGAR, for fiscal year 2024 (year ended September 1, 2024), filed on October 9, 2024. The two values were 254,453 in my CSV and 254,453 in the 10-K, so they match. I also checked the entire Revenue growth column and found that the 19 negative values are exactly the 19 rows marked Decrease, so no sign was lost.

## A source I checked

I am looking for the locations of Costco warehouses, to find which communities in California are underserved. I would use the Kaggle dataset "Complete store locations of costco" (https://www.kaggle.com/datasets/polartech/complete-store-locations-of-costco). Its form is a ZIP file with a table, and its origin is BarkingData, a third party that collected the stores from Costco's official mobile app. I picked it because it is ready to download as a table and covers the U.S. But it is a stand-in: it was last updated in May 2022, so it misses the warehouses Costco opened since then, and it is not from the producer. Costco's own warehouse locator is the primary source and is more current, but it has no download.

## Which method first

I want to know where the Costco warehouses are located, to answer whether Costco is underserving certain communities in California. The data is held on Kaggle, published by BarkingData, as a ZIP file with a table. I would try downloading the Kaggle dataset first, because it is already a table that is ready to download, so I would not need an API, a connector or scraping. I would check it by comparing the database against the Costco webpage, counting the California warehouses in both and checking a few addresses. Because the dataset is from 2022, I expect some newer warehouses to be missing, and in that case I would try scraping Costco's own warehouse list. If this were client data, I would not let private information pass through my agent, for security and privacy reasons. I would have a script read the file and write the results, like in the Census pull, so the rows never go through the model.


## Which method first

I want to know where the Costco warehouses are located, to answer whether Costco is underserving certain communities in California. The data is held on Kaggle, published by BarkingData, as a ZIP file with a table. I would try downloading the Kaggle dataset first, because it is already a table that is ready to download, so I would not need an API, a connector or scraping. I would check it by comparing the database against the Costco webpage, counting the California warehouses in both and checking a few addresses. Because the dataset is from 2022, I expect some newer warehouses to be missing, and in that case I would try scraping Costco's own warehouse list. If this were client data, I would not let private information pass through my agent, for security and privacy reasons. I would have a script read the file and write the results, like in the Census pull, so the rows never go through the model.

