# MidPoint 🗺️📍

MidPoint is an intersection-based trip planning application. It allows multiple users to place their starting locations on a map, draws travel-distance radii around them, and calculates the exact "Venn diagram" overlap where everyone can easily meet. It then queries a spatial database to suggest relevant places (restaurants, cafes, parks) inside that specific intersection.

Built with a strict **zero-budget** architecture, MidPoint relies entirely on open-source tools and free-tier hosting, completely bypassing expensive commercial APIs like Google Places or Mapbox.

---

## ✨ Features

- **Browser-Side Spatial Math:** Uses Turf.js to calculate complex geometric intersections directly on the client, saving backend compute resources.
- **Self-Hosted POI Data:** Extracts specific regional point-of-interest data from OpenStreetMap (Overpass API) to eliminate API rate limits and costs.
- **Lightning Fast Queries:** Utilizes a Supabase PostGIS database with GIST spatial indexing to filter thousands of locations in milliseconds.
- **Interactive UI:** A clean, responsive Leaflet.js map with custom point plotting and dynamic GeoJSON rendering.

---

## 🛠️ Tech Stack

### Frontend

- HTML5 / CSS3 / Vanilla JavaScript
- Leaflet.js (Map Rendering)
- Turf.js (Spatial Analysis & Geometry)

### Backend

- Python 3
- FastAPI (RESTful API)
- psycopg2 (PostgreSQL adapter)

### Database & Data

- Supabase (PostgreSQL + PostGIS Extension)
- OpenStreetMap / Overpass API (Data Source)

---

## 🚀 Local Setup

### Prerequisites

- Python 3.8+
- A free Supabase account
- Git

### 1. Database Configuration

Create a new Supabase project and run the following SQL in the SQL Editor:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE places (
    id SERIAL PRIMARY KEY,
    osm_id BIGINT UNIQUE NOT NULL,
    name VARCHAR(255),
    amenity VARCHAR(100),
    location GEOMETRY(Point, 4326)
);

CREATE INDEX places_location_idx
ON places USING GIST (location);
```

### 2. Environment Setup

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/YourUsername/MidPoint.git
cd MidPoint

python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://postgres.your_project_ref:[YOUR-PASSWORD]@aws-0-region.pooler.supabase.com:6543/postgres
```

### 3. Data Ingestion

Populate the database with OpenStreetMap data:

```bash
python ingest_osm.py
```

> You can adjust the `BOUNDING_BOX` coordinates inside `ingest_osm.py` to target a specific city or region.

### 4. Run the Application

Start the backend:

```bash
uvicorn main:app --reload
```

Once the backend is running at `http://127.0.0.1:8000`, open `index.html` in a modern browser.

---

## 🚢 Deployment

| Component | Platform |
|-----------|----------|
| Database | Supabase |
| Backend | Render (Free Tier) |
| Frontend | GitHub Pages |

---

## 📖 Project Summary

MidPoint is a full-stack, zero-budget spatial application designed to find the perfect meeting spot for groups. By plotting user locations and calculating overlapping travel radii in the browser using Turf.js, the application identifies a precise intersection zone. A Python/FastAPI backend then leverages a self-hosted PostGIS database populated with OpenStreetMap data to instantly recommend points of interest within that specific area, bypassing costly commercial mapping APIs entirely.
