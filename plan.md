# Weather-Aware Truck Routing — Project Plan

## Tech Stack
- **Frontend:** React (Vite + TypeScript), Tailwind CSS, Leaflet (`react-leaflet` + `leaflet.heat`)
- **Backend:** Django + Django REST Framework (DRF), `django-cors-headers`, `requests`/`httpx`, `polyline` / `geopy`
- **Free APIs:**
  - Geocoding: Nominatim (OpenStreetMap)
  - Routing: OpenRouteService (or OSRM)
  - Weather (0–48h hourly): Open-Meteo
- **Hosting:** Vercel/Netlify (Frontend) + Render/Railway (Backend)

---

## Step 1: Project Setup & Repository
1. Initialize Git repository and create `backend/` (Django) and `frontend/` (React + Vite) folders.
2. Set up Python virtual environment, install `django`, `djangorestframework`, `django-cors-headers`, `requests`, `polyline`, `geopy`.
3. Configure Django `settings.py` (CORS, REST framework, in-memory cache for API responses).
4. Set up React with Vite + TypeScript, Tailwind CSS, and `react-leaflet` + `leaflet.heat`.

## Step 2: Backend — Geocoding & Route Generation
1. Build a geocoding helper using **Nominatim** to convert Origin & Destination strings into `(lat, lon)`.
2. Build a routing helper using **OpenRouteService** (or **OSRM**) to fetch **3 alternative routes** with geometry (polyline), total distance, and total duration.
3. Decode each route's polyline into `(lat, lon)` coordinates.

## Step 3: Backend — Checkpoint Sampling & ETA Calculation
1. Implement a distance-based sampler that walks along each route's coordinates and places checkpoints every **10 / 25 / 50 miles** (configurable by the user).
2. Calculate the **Estimated Arrival Time (ETA)** at each checkpoint:
   `checkpoint_eta = departure_time + (distance_so_far / total_distance) * total_duration`.

## Step 4: Backend — Weather Fetching & Risk Scoring
1. Query **Open-Meteo** for hourly forecasts (wind speed in mph, rain in in/hr, snow in in/hr) covering the 0–48 hour window.
   - *Tip:* Batch or cache weather requests by rounded lat/lon grid cells to keep response times fast.
2. Match each checkpoint's ETA to the closest forecast hour.
3. Implement the **Risk Rules** engine:
   - **Wind:** `<25` Low, `25–34` Moderate, `35–44` High, `45–54` Severe, `≥55` No Travel
   - **Rain:** `<0.10` Low, `0.10–0.25` Moderate, `0.25–0.50` High, `0.50–1.00` Severe, `>1.00` No Travel
   - **Snow:** `<0.5` Low, `0.5–1.0` Moderate, `1.0–2.0` High, `2.0–3.0` Severe, `>3.0` No Travel
   - **Overall checkpoint risk** = highest severity among Wind, Rain, Snow.
4. Apply **Load Rules** (overrides):
   - `≥55 mph` → **No Travel** (any load)
   - `45–54 mph` AND `>30,000 lb` → **No Travel**
   - `35–44 mph` AND `>40,000 lb` → **Severe**

## Step 5: Backend — Route Recommendation & Heatmap Data
1. Aggregate metrics per route:
   - Severe miles, High miles, Moderate miles, Low miles, No Travel miles
   - Average risk score
   - Total travel time & total distance
2. Rank and recommend the best route using the priority order:
   1. Fewest **Severe** (and No Travel) miles
   2. Fewest **High** miles
   3. Lowest **average risk**
   4. Shortest **travel time**
3. Return a clean JSON response with all 3 routes, their checkpoints (with ETAs & risk levels), summaries, the recommended route, and corridor weather grid data for the **0–48 hour heatmap**.

## Step 6: Frontend — Input Form & Route Summaries
1. Build the input form: Origin, Destination, Departure Date/Time, Load Weight (lb), and Checkpoint Interval (10 / 25 / 50 miles).
2. Display loading states and clear error handling.
3. Render **Route Summary Cards** for all 3 routes showing:
   - Recommended badge
   - Total time, distance, and risk breakdown (Severe/High/Moderate/Low miles)
   - Clicking a card highlights/focuses that route on the map.

## Step 7: Frontend — Interactive Map & 0–48h Weather Heatmap
1. Render all 3 routes on the **Leaflet** map, color-coded or styled clearly (e.g., recommended route highlighted).
2. Render **checkpoint markers** along the routes with popups/tooltips showing ETA, wind/rain/snow values, and risk level.
3. Add the **Weather Heatmap** layer along the trip corridor.
4. Add the **0–48 hour forecast slider** so sliding it smoothly updates the heatmap layer in real time.

## Step 8: Testing, Polish & Deployment
1. Test edge cases: heavy loads (`>30,000 lb`, `>40,000 lb`), extreme weather, short vs. long trips, and invalid addresses.
2. Deploy Django backend (Render/Railway) and React frontend (Vercel/Netlify) with environment variables configured.
3. Write a clear `README.md` (setup, architecture, API choices, and risk logic).
4. Record a **5–10 minute Loom walkthrough** demonstrating the app, map/heatmap smoothness, and code structure.
