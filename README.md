# [Removal Record](https://coolcode.ca/removalrecord/)

By Jeffrey Dyer

Compare immigration removals reported to Parliament with CBSA’s statistical tables. See how order types and reporting dates affect the answer.

<!-- coolcode:guide -->
Choose September 2026. Compare the dated report to Parliament with the separate CBSA table. Keep monthly enforcement apart from the inventory of outstanding cases.
<!-- /coolcode:guide -->

## Sources and interpretation

Adapted from Canada Border Services Agency public tables, accessed December 24, 2026. No endorsement implied. Save only aggregate published totals. Keep two independently dated series.

* Run `python3 refresh.py` to check for each new monthly release for the [reports to Parliament](https://www.cbsa-asfc.gc.ca/pd-dp/reports-rapports/menu-eng.html). April to October 2026 are available in this capture. Each row separates orders enforced in a month from the inventory at the reported date. An inventory may include cases subject to stays, other obstacles or pending verification. A person can move between categories. Never add monthly inventories or treat them as counts of people immediately subject to removal.
* Run `python3 rolling.py` for [immigration removal statistics](https://www.cbsa-asfc.gc.ca/agency-agence/reports-rapports/security-securite/removals-renvois-eng.html). The seed contains the regional and order-type breakdowns for 2020–25 by year and January–October 2026 by month. Missing future months are excluded. Both breakdowns describe the same underlying volume. Pick a single table and use either its components or its grand total. Review new periods when the annual layout rolls over.

The monthly reports flag delayed entry of departure confirmations. For September 2026 the report to Parliament has 1,429 removals and the separate rolling table has 1,733. Preserve both. The sources alone do not attribute every difference to a single cause. Deportation is one order type, and a refugee claim decision is a separate event.

Requires Python 3.11+, curl and requirements.txt. Capture logs include retrieval time, source addresses and hashes for each publication. Reuse prior files when the extract is identical.


The expanded rolling capture has 326 rows from tables 1, 2, 3 and 5 covering region, category of inadmissibility, order type and escort status. All four classifications must reconcile to the same published figure for each period. A separate 84-row inventory extract records the published administrative and legislative subcategories, whose sums must match their parent figures. These components are already included in those figures.

The display preserves prior months even when the rolling table starts a new year. It chooses the latest saved version of each observation, preserving earlier CSV files for review. The gap is the rolling total minus the parliamentary count. A missing monthly observation never becomes zero. Changes to the index, year coverage or category labels require a review of the parser and explanatory text.


## Expand or customize

The website runs locally in the visitor's browser. Public files live in web/. The site's shared navigation and anonymous aggregate counters receive no selected values. The [public dataset](https://coolcode.ca/removalrecord/data.json) is a JSON export of the same values used for the display. See [the last successful check](https://coolcode.ca/removalrecord/status.json) for the UTC check time. Observation dates and report editions are separate.

Use Python 3.12 on Linux with curl, zoneinfo, Node 24 and the packages in requirements.txt if present. From a clean checkout run the following commands.

```sh
if test -f requirements.txt; then python3 -m pip install -r requirements.txt; fi
python3 scripts/sources.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m pip install -r tests/browser-requirements.txt
python3 -m playwright install chromium
python3 tests/browser_smoke.py
python3 -m http.server 8000 --directory dist
```

For an offline build use the committed evidence and run only python3 scripts/build.py. To add a source, extend the appropriate parser and its domain checks, register a new program in collection.json if necessary, and update build.py and web/app.js to handle both the older and expanded data. Run scripts/sources.py to validate the extraction and rebuild the export. Do not edit saved editions. Review new classifications and suppression flags, inspect the diff, run the tests and commit the validated data with the code.

The refresh workflow checks weekly at the UTC schedule in .github/workflows/refresh.yml. Its manual dispatch repeats the same check. Each validated run adds a dated receipt in checks/. An unrecognized edition, download error or failed test stops the workflow before the archive commit or Pages upload. The separate guard covers the collector and its own schedule. Update the hub operations inventory alongside any schedule change. Push main for GitHub Pages with Actions as the source. PRs only build and check. Never commit dist/.
