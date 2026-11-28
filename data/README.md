# Vianota · Turkey province lookup table

`turkey-provinces.json` is the table the Vianota app uses to show which share of a Turkish province you have driven through. It maps zoom-13 Web Mercator tiles to one of the 81 provinces (row by row, runs of `[x start, length, province index]`) and lists each province's area in km².

- **Source:** [geoBoundaries](https://www.geoboundaries.org/) TUR ADM1 (simplified), derived from OpenStreetMap.
- **Attribution:** © OpenStreetMap contributors.
- **License:** this derived table is made available under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/), the same terms as the source data. See <https://www.openstreetmap.org/copyright>.
- **How it was made:** `python3 il_tablosu.py <geoBoundaries-TUR-ADM1_simplified.geojson> turkey-provinces.json` (standard library only). A tile belongs to the province that contains its centre, so borders and coasts are accurate to about ±2 km.

Türkçe: Bu tablo Vianota'nın Keşif ekranındaki il yüzdesi için kullanılır. Kaynak OpenStreetMap verisidir (geoBoundaries üzerinden); türetilmiş tablo aynı lisansla (ODbL) paylaşılır.
