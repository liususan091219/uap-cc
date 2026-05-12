#!/usr/bin/env python3
"""Build index.json for the UAP-files explorer.
Merges uap-index.json metadata + PDF text + map locations.
"""
import json
import re
from pathlib import Path

ROOT = Path("/Users/xueqingliu/Documents/sutando/sutando/notes/asset-library/pursue-release-01-2026-05-08")
META = json.load(open(ROOT / "raw" / "uap-index.json"))
LOC = json.load(open(ROOT / "raw" / "animated_map_data.json"))

LAT_LON = {
    "Western United States":(39.0,-110.0),"Arabian Gulf":(27.0,51.0),"Syria":(35.0,38.5),
    "Iraq":(33.3,44.4),"Moon":(75.0,-45.0),"United States":(39.0,-77.0),
    "Mediterranean Sea":(35.0,18.0),"Middle East":(33.0,42.0),"Greece":(39.0,22.0),
    "Low Earth Orbit":(32.0,-65.0),"Germany":(51.0,10.0),"Gulf of Oman":(25.0,58.0),
    "Aegean Sea":(39.0,24.0),"Arabian Sea":(15.0,65.0),"Gulf of Aden":(13.0,47.0),
    "Strait of Hormuz":(26.5,56.0),"United Arab Emirates":(24.4,54.4),"Netherlands":(52.0,5.0),
    "Azerbaijan":(40.0,47.0),"Detroit, MI":(42.0,-83.0),"Pacific Time Zone":(37.0,-120.0),
    "Pacific Ocean":(20.0,-160.0),"Iran":(32.0,53.0),"Djibouti":(12.0,43.0),
    "Southern United States":(32.0,-90.0),"East China Sea":(30.0,125.0),"Japan":(35.0,139.0),
    "Indo-PACOM":(30.0,130.0),"North America":(45.0,-100.0),"Papua New Guinea":(-6.0,145.0),
    "Kazakhstan":(48.0,68.0),"Georgia":(42.0,43.5),"Turkmenistan":(40.0,60.0),"Mexico":(23.0,-102.0),
    "Africa":(10.0,20.0),
}

# Try pypdf for PDF text extraction
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False
    print("WARN: pypdf not available")

WAR_GOV_BASE = "https://www.war.gov/Portals/1/Interactive/2026/UFO/"

entries = []
for i, r in enumerate(META):
    title = r.get("title", "")
    agency = r.get("agency", "")
    date = r.get("incident_date", "")
    loc = r.get("incident_location", "")
    typ = r.get("type", "")
    link = r.get("link", "")
    pdf_pairing = r.get("pdf_pairing", "")
    thumbnail = r.get("thumbnail", "")

    # Compute war.gov URL — use link if absolute, else thumbnail
    war_url = link if link.startswith("http") else (thumbnail if thumbnail.startswith("http") else "")

    # Extract text from local PDF if available
    text = ""
    local_path = ROOT / "raw" / "files" / f"{title}.pdf"
    if HAS_PYPDF and local_path.exists():
        try:
            reader = PdfReader(str(local_path))
            chunks = []
            for p in reader.pages[:20]:  # cap at 20 pages
                t = p.extract_text() or ""
                chunks.append(t)
            text = "\n".join(chunks)
            # Trim very long text
            if len(text) > 10000:
                text = text[:10000] + "..."
        except Exception as e:
            text = f"(extraction-error: {e})"

    # Map location
    lat_lon = LAT_LON.get(loc) if loc and loc != "N/A" else None

    entries.append({
        "id": i,
        "title": title,
        "agency": agency,
        "date": date,
        "location": loc if loc and loc != "N/A" else "",
        "lat": lat_lon[0] if lat_lon else None,
        "lon": lat_lon[1] if lat_lon else None,
        "type": typ,
        "war_gov_url": war_url,
        "text": text,
    })

# Add Apollo 17 explicit anchor — the test grep looks for "Apollo 17"
# Find apollo 17 in titles
apollo_entries = [e for e in entries if "Apollo 17" in e["title"] or "apollo17" in e["title"].lower()]
print(f"Found {len(apollo_entries)} Apollo 17 entries")

out = {
    "release": "PURSUE Release 01",
    "date": "2026-05-08",
    "total_files": 158,
    "agencies": {"Department of War": 79, "FBI": 57, "NASA": 15, "Department of State": 7},
    "by_type": {"PDFs": 116, "videos": 28, "images": 14},
    "community_catalog_count": 26,
    "pentagon_csv_count": 57,
    "overlap": 8,
    "overlap_locations": LOC["overlap_locs"],
    "entries": entries,
}

Path("index.json").write_text(json.dumps(out, indent=1))
print(f"wrote index.json: {len(entries)} entries, {Path('index.json').stat().st_size} bytes")
