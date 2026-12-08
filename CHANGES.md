# Changes

## 2026-12-08 - CSV downloads obey the fleet-wide switch

- Every Download CSV control is wrapped in `CsvGate` (`src/components/CsvGate.tsx`) and shows only when
  `csvDownload` is `true` in `OhioCounties\react-app\public\fleet-flags.json`, read on start through the
  vendored `src/vendor/fleet-flags`. Hidden unless the switch says show.
- Help text that mentions the download keeps its wording and, while the switch is off, adds that the
  download may be turned on by request and confirmation (`CsvOffNote`).
- This hides the buttons only; the app's data files are still publicly readable.

## 2026-12-08 - link preview

- `index.html` carries the link-preview tags (og:title, og:description, og:url, og:image, twitter:card),
  so a link shared on Facebook, LinkedIn or a messaging app shows a title, a sentence and a picture.
- `react-app/public/og-image.png` (1200x630) is drawn from the app's own data by
  `tools/make-og-image.py`: the county outlines with every EPA ACRES site as a dot, the site count and the four counties with the most. Re-run it when the data changes (needs Pillow).
- Footer: the fleet's copyright line, between the data date and the build stamp.

## 2026-09-26 — Hand-picked sites

- New hand-picked layer (teal diamonds) with 12 well-known former industrial
  sites that aren't in EPA ACRES: McDonald Steel, Niles Generating Station,
  Warren Steel/Copperweld, Campbell Works (Casey Drive), Republic Steel
  (Lorain, Canton), Avon Lake, Eastlake and Lake Shore power plants, Cleveland
  Thermal, Westinghouse (Mansfield), and W.C. Beckjord.
- Each has status, summary, owner, acreage, cleanup/funding program, and cited
  sources; data lives in `src/data/curated-sites.json`.
- Sidebar section, detail dialog, View → Hand-picked Sites cards, Layers
  toggle, legend entry, stats count, and CSV export include them.
- Tests: every entry inside its county, has https sources, and isn't within
  0.1 mile of an ACRES site.

## 2026-09-26 — Initial release

- New fleet app: interactive map + directory of all 1,776 EPA ACRES brownfield
  properties in Ohio (74 of 88 counties).
- Map with CARTO Voyager / Esri satellite basemaps, county outlines, and
  sites-per-county shading that fades at street zoom.
- Search (name, address, city, ZIP, ACRES ID), county filter (list or map
  click), Near-me distance sort with two-stage geolocation.
- Site detail dialog with copyable IDs/coordinates, Google Maps, Directions,
  EPA facility record, and Suggest an edit (config/contact.ts).
- Sites Table (sortable) and County Summary views; CSV export of the current
  filter (UTF-8 BOM, RFC-4180).
- Hamburger accordion main menu (View, Basemap, Layers, Tools, Data Sources,
  My Ohio Pages, Links) and footer build timestamp.
- `npm run data` refresh script (EPA query + point-in-polygon county
  assignment); vitest coverage for geo and CSV helpers.
