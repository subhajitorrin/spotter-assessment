# Weather-Aware Truck Routing

A full-stack **React + Django** web application that helps truck drivers choose the safest route based on **weather forecasts, load weight, and travel time**.

## Features

- **3 Route Options:** Generates up to 3 alternative routes between an origin and destination.
- **Dynamic Weather Sampling:** Samples hourly weather forecasts (wind, rain, snow) every **10 / 25 / 50 miles** using the truck's estimated arrival time (ETA) at each checkpoint.
- **Risk & Load-Weight Engine:** Classifies each checkpoint as `Low`, `Moderate`, `High`, `Severe`, or `No Travel` based on weather thresholds and load-weight overrides.
- **Smart Route Recommendation:** Ranks routes by fewest Severe miles, fewest High miles, lowest average risk, and shortest travel time.
- **Interactive Map & 0–48h Heatmap:** Displays all routes, checkpoints, risk levels, ETAs, and a weather heatmap along the trip corridor with a 0–48 hour forecast slider.

## Tech Stack

- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Leaflet (`react-leaflet`, `leaflet.heat`) with **OpenStreetMap** map tiles
- **Backend:** Django, Django REST Framework, `django-cors-headers`, `geopy`, `polyline`, `requests`
- **APIs (Free, No API Key Required):**
  - **Nominatim** (powered by **OpenStreetMap** data) — Geocoding (converts city/address names to `(lat, lon)`)
  - **OSRM** (powered by **OpenStreetMap** road network) — Routing (generates up to 3 alternative driving routes)
  - **Open-Meteo** (powered by global NOAA/ECMWF/DWD weather models) — 0–48h hourly weather forecasts (wind, rain, snow)

## Architecture & Data Flow

```mermaid
flowchart TD
    A["1. User Input (React Form)<br/>Origin, Destination, Departure Time, Load Weight, Interval (10/25/50 mi)"] --> B["2. POST /api/routes/ (Django REST Framework)"]
    B --> C["3. Geocoding (Nominatim)<br/>Convert Origin & Destination to (lat, lon)"]
    C --> D["4. Route Generation (OSRM)<br/>Fetch up to 3 alternative routes & decode polylines"]
    D --> E["5. Checkpoint Sampling & ETA<br/>Sample points every 10/25/50 mi & compute ETA per checkpoint"]
    E --> F["6. Parallel Weather Fetch (Open-Meteo)<br/>Fetch 0–48h hourly wind, rain & snow (cached by 0.1° grid)"]
    F --> G["7. Risk & Load-Weight Engine<br/>Classify Low / Moderate / High / Severe / No Travel"]
    G --> H["8. Route Recommendation & Heatmap<br/>Rank: Severe mi -> High mi -> Avg Risk -> Travel Time<br/>Build 49 hourly heatmap frames (0–48h)"]
    H --> I["9. Interactive Map UI (React + Leaflet)<br/>Render routes, color-coded checkpoints, popups & 0–48h heatmap slider"]
```

## Local Setup

### 1. Backend (Django)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API will run at `http://127.0.0.1:8000`.

### 2. Frontend (React + Vite)

```bash
cd frontend
bun install
bun dev
```

The app will run at `http://localhost:5173`.
