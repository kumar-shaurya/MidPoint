import os
import json
import psycopg2
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Initialize FastAPI app
app = FastAPI(title="MidPoint Spatial API")

# Setup CORS so your frontend can talk to your backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, change this to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Model to validate incoming GeoJSON requests
class IntersectionRequest(BaseModel):
    geometry: Dict[str, Any]  # Expecting a standard GeoJSON geometry object (Polygon)

def get_db_connection():
    try:
        return psycopg2.connect(DATABASE_URL)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {e}")

@app.get("/")
def health_check():
    return {"status": "MidPoint Backend is Running!"}

@app.post("/api/places/intersect")
def get_places_in_intersection(payload: IntersectionRequest):
    """
    Takes a GeoJSON Polygon and returns all places falling within it.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Convert the Python dictionary geometry to a JSON string for PostgreSQL
        geojson_str = json.dumps(payload.geometry)

        # The PostGIS Magic: 
        # ST_GeomFromGeoJSON translates the frontend polygon into database geometry.
        # ST_Intersects finds every row in our database that touches or is inside that polygon.
        query = """
            SELECT osm_id, name, amenity, ST_AsGeoJSON(location)
            FROM places
            WHERE ST_Intersects(
                location, 
                ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326)
            );
        """
        
        cursor.execute(query, (geojson_str,))
        rows = cursor.fetchall()
        
        # Format the results back into a clean list of dictionaries
        results = []
        for row in rows:
            results.append({
                "osm_id": row[0],
                "name": row[1],
                "amenity": row[2],
                # Parse the PostGIS GeoJSON string back into a Python dictionary
                "location": json.loads(row[3]) 
            })

        return {"count": len(results), "places": results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()