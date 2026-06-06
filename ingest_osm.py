import os
import requests
import psycopg2
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Overpass API Query for Amenities (Change the bounding box to your target area)
# Bounding box format: (South, West, North, East) 
# Example below is a bounding box wrapping around a major urban sector (e.g., Chennai area: 12.8, 80.0, 13.2, 80.3)
BOUNDING_BOX = "12.80,80.00,13.20,80.30" 

OVERPASS_QUERY = f"""
[out:json][timeout:180];
(
  node["amenity"~"restaurant|cafe|fast_food|food_court|pub|bar|marketplace|mall"]({BOUNDING_BOX});
  node["tourism"~"attraction|theme_park|viewpoint"]({BOUNDING_BOX});
);
out body;
"""

def fetch_and_ingest():
    url = "https://overpass-api.de/api/interpreter"
    print("📡 Fetching spatial data from OpenStreetMap (Overpass API)...")
    
    # Add strict headers to bypass the 406 anti-bot protection
    headers = {
        "User-Agent": "MidPoint-Spatial-App/1.0 (local development)",
        "Accept": "application/json"
    }
    
    try:
        # Pass the raw query encoded in utf-8, bypassing form-data formatting
        response = requests.post(url, data=OVERPASS_QUERY.encode('utf-8'), headers=headers)
        response.raise_for_status()
        osm_data = response.json()
        elements = osm_data.get("elements", [])
        print(f"📥 Found {len(elements)} relevant Points of Interest.")
    except Exception as e:
        print(f"❌ Failed to fetch data from OSM: {e}")
        return

    print("🔌 Connecting to Supabase for bulk ingestion...")
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        insert_query = """
        INSERT INTO places (osm_id, name, amenity, location)
        VALUES (%s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
        ON CONFLICT (osm_id) DO UPDATE 
        SET name = EXCLUDED.name, amenity = EXCLUDED.amenity;
        """
        
        success_count = 0
        for el in elements:
            osm_id = el.get("id")
            tags = el.get("tags", {})
            name = tags.get("name", "Unnamed Location")
            
            amenity = tags.get("amenity") or tags.get("tourism") or "place"
            
            lon = el.get("lon")
            lat = el.get("lat")
            
            if lon and lat:
                cursor.execute(insert_query, (osm_id, name, amenity, lon, lat))
                success_count += 1
                
        conn.commit()
        print(f"✅ Successfully ingested {success_count} POIs into your PostGIS database!")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Database ingestion failed: {e}")

if __name__ == "__main__":
    fetch_and_ingest()