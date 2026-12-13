# OrbitInsight: Satellite Metadata Collection
# Source: Copernicus Data Space Ecosystem STAC API
# Purpose: Retrieve, validate and export satellite metadata

from pystac_client import Client
import csv

# Step 1: Connect to the Copernicus STAC catalogue
catalog_url = "https://stac.dataspace.copernicus.eu/v1/"
catalog = Client.open(catalog_url)

print("Connected to Copernicus satellite catalogue.")

# Step 2: Search for Sentinel-2 products
search = catalog.search(
    collections=["sentinel-2-l2a"],
    bbox=[77.3, 12.7, 77.8, 13.2],
    datetime="2025-01-01T00:00:00Z/2025-03-31T23:59:59Z",
    max_items=20,
    filter={
        "op": "<=",
        "args": [
            {"property": "eo:cloud_cover"},
            20
        ]
    },
    filter_lang="cql2-json"
)

# Step 3: Collect metadata
records = []
seen_records = set()

for item in search.items():
    metadata = item.properties
    bbox = item.bbox

    # Use product ID and bounding box together to identify a record.
    # Different tiles can have the same displayed product ID.
    record_key = (item.id, tuple(bbox) if bbox else None)

    if record_key in seen_records:
        continue

    seen_records.add(record_key)

    records.append({
        "product_id": item.id,
        "acquisition_datetime": metadata.get("datetime"),
        "satellite_platform": metadata.get("platform"),
        "cloud_cover_percent": metadata.get("eo:cloud_cover"),
        "processing_level": metadata.get("processing:level"),
        "instrument": ", ".join(metadata.get("instruments") or []),
        "product_type": metadata.get("product:type"),
        "west_longitude": bbox[0] if bbox else None,
        "south_latitude": bbox[1] if bbox else None,
        "east_longitude": bbox[2] if bbox else None,
        "north_latitude": bbox[3] if bbox else None
    })

# Step 4: Export metadata to a CSV file
output_file = "sentinel2_metadata.csv"

fieldnames = [
    "product_id",
    "acquisition_datetime",
    "satellite_platform",
    "cloud_cover_percent",
    "processing_level",
    "instrument",
    "product_type",
    "west_longitude",
    "south_latitude",
    "east_longitude",
    "north_latitude"
]

with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)

# Step 5: Display the results summary
print("\nMetadata collection completed.")
print("Records saved:", len(records))
print("CSV file:", output_file)
print("Date range: January-March 2025")
print("Maximum cloud cover: 20%")
print("\nNext step: inspect the CSV before importing it into MySQL.")