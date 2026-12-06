# RoadVoice Maps — Europe
Public catalog for downloadable offline country/region packages. The catalog is not a map download and raw OSM PBFs are not installed directly on a phone. Regions marked not_ready must remain unavailable in the app. A package becomes available only after all assets are produced, checked, published, and device-tested.

## Components
- PMTiles vector map (OpenMapTiles schema), bundled offline style, glyphs and sprites.
- Valhalla routing tiles derived from one coherent graph build. Never combine overlapping independently built national routing graphs. Country routing subsets must use the same graph build ID and reference-compatible tiles.
- SQLite search DB with FTS5 and RTree, including OSM IDs, language variants, address/postcode and POI data.
- Split archives into 512 MiB or smaller parts, with byte sizes and SHA-256 for each part and the assembled file. Only immutable release URLs. Reject unsafe paths, mismatched graph IDs and bad hashes.
- Download into staging, support resuming, verify, then atomically activate a complete version. Retain the previous verified version until activation succeeds.

Map data: OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright. Derived databases must meet ODbL obligations. Source extracts: Geofabrik. Respect the applicable terms for each additional dataset, style, font and sprite. Test assets are explicitly not a production graph. The public catalog contains no private application source or signing keys.