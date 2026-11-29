# December Visit 2026

This folder holds the source of the "December Visit 2026" page. The page is the plan for the visit of Brianna and Phil to Palaiseau, from 6 to 15 December 2026. It is published as a claude.ai artifact at https://claude.ai/artifact/RRTHXU72raxsLB9BG53HyL. That link is currently shared as "anyone with the link".

## Files

- `visit_template.html` is the page source. It has six tabs: Overview, Hour by hour, Map, Itinerary, Budget and To do. Edit this file, not the generated one. The two maps are left out as the placeholders `{{OVERVIEW}}` and `{{PARIS}}`.
- `build_map.py` draws the two maps as inline SVG and writes `overview.svg` and `paris.svg`.
- `december-visit.html` is the template with both maps filled in. This is the file that gets published.
- `img/` holds the place photos. They are Wikimedia Commons thumbnails, and each place card links to its source page.
- `routes/` holds the driving routes from the public OSRM server: Palaiseau → Gare du Nord → Chambord → Amboise, the Amboise–Chenonceau loop back home, Chartres, and CDG.

## Rebuild the page

`build_map.py` needs three Natural Earth files (10m countries, rivers and lakes). They are 25 MB, so they are not kept in the repo. The script expects them in one directory, together with the route files:

```bash
D=$WORK_DATA/december_visit_dl; mkdir -p $D && cp routes/*.json $D/
for f in admin_0_countries rivers_lake_centerlines lakes; do
  curl -sSL -o $D/${f/admin_0_countries/countries}.geojson \
    https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_$f.geojson
done
mv $D/rivers_lake_centerlines.geojson $D/rivers.geojson
python3 build_map.py $D .
python3 -c "t=open('visit_template.html').read(); t=t.replace('{{OVERVIEW}}',open('overview.svg').read()).replace('{{PARIS}}',open('paris.svg').read()); open('december-visit.html','w').write(t)"
```

If only the text changes, skip the map step and run just the last line.

## Publish

Publish `december-visit.html` to the same artifact URL, and pass the photos in `img/` as files with the published path `img/<name>`. The photos are already on the artifact. A text-only update therefore only needs the page itself.

## Where the facts come from

- **Their flights:** Delta DL98 and DL97, from Dylan's Google Calendar. The times come from Delta's published schedule, not from a booking confirmation.
- **Our own trains:** the Geneva trains are from the SNCF confirmation email.
- **Everything else:** the concert, the match, the Amsterdam Light Festival and the prices come from web listings, and the page names its sources. The budget is an estimate made of ranges, not quotes.
