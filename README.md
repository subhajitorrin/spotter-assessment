# Weather-Aware Truck Routing

A full-stack **React + Django** web application that helps truck drivers choose the safest route based on **weather forecasts, load weight, and travel time**.

## Features
- **3 Route Options:** Generates up to 3 alternative routes between an origin and destination.
- **Dynamic Weather Sampling:** Samples hourly weather forecasts (wind, rain, snow) every **10 / 25 / 50 miles** using the truck's estimated arrival time (ETA) at each checkpoint.
- **Risk & Load-Weight Engine:** Classifies each checkpoint as `Low`, `Moderate`, `High`, `Severe`, or `No Travel` based on weather thresholds and load-weight overrides.
- **Smart Route Recommendation:** Ranks routes by fewest Severe miles, fewest High miles, lowest average risk, and shortest travel time.
- **Interactive Map & 0–48h Heatmap:** Displays all routes, checkpoints, risk levels, ETAs, and a weather heatmap along the trip corridor with a 0–48 hour forecast slider.

## Tech Stack
- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Leaflet (`react-leaflet`, `leaflet.heat`)
- **Backend:** Django, Django REST Framework, `django-cors-headers`, `geopy`, `polyline`, `requests`
- **APIs (Free):** Nominatim (Geocoding), OSRM / OpenRouteService (Routing), Open-Meteo (0–48h Weather)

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
