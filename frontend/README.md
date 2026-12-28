# Weather-Aware Truck Routing — Frontend

React + TypeScript + Vite + Tailwind CSS + Leaflet frontend for visualizing truck routes, weather risk checkpoints, route recommendations, and a 0–48 hour corridor weather heatmap.

## How the Frontend Works

```mermaid
flowchart TD
    A["App.tsx<br/>Manages trip state, selected route, loading & errors"] --> B["RouteForm.tsx<br/>Origin, Destination, Departure Time, Load Weight, Interval (10/25/50 mi)"]
    B --> C["api/routes.ts<br/>POST /api/routes/ to Django backend"]
    C --> D["RouteSummaryCard.tsx<br/>Shows Recommended badge, distance, ETA, avg risk & miles per risk level"]
    C --> E["RouteMap.tsx (Leaflet)<br/>Draws all routes & color-coded checkpoint markers with ETA/weather popups"]
    E --> F["HeatmapLayer.tsx (leaflet.heat)<br/>Renders 0–48h weather heatmap controlled by the forecast slider"]
```

## Key Files
- `src/App.tsx` — Main layout (sidebar for form & route cards, right panel for the map).
- `src/api/routes.ts` — Typed `fetchRoutePlan()` client using `VITE_API_BASE_URL` (defaults to `http://127.0.0.1:8000`).
- `src/types/routing.ts` — TypeScript interfaces for routes, checkpoints, weather, risk levels, and heatmap frames.
- `src/components/RouteForm.tsx` — Trip input form with 10 / 25 / 50-mile checkpoint interval selector.
- `src/components/RouteSummaryCard.tsx` — Interactive route cards; clicking a card highlights that route on the map.
- `src/components/RouteMap.tsx` — OpenStreetMap + polylines + color-coded checkpoint markers + 0–48h forecast slider.
- `src/components/HeatmapLayer.tsx` — `leaflet.heat` wrapper that smoothly updates heatmap intensity as you scrub the slider.

## Local Development
```bash
bun install
bun dev
```
Runs at `http://localhost:5173`.

## Production Build
```bash
bun run build
```
Set `VITE_API_BASE_URL` to your deployed Django backend URL (e.g., on Railway) before deploying to Vercel.
