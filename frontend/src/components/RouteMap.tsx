import L from 'leaflet';
import { useEffect, useMemo, useState } from 'react';
import { CircleMarker, MapContainer, Polyline, Popup, TileLayer, useMap } from 'react-leaflet';
import type { RiskLevel, RoutePlanResponse } from '../types/routing';
import { HeatmapLayer } from './HeatmapLayer';

interface RouteMapProps {
  data: RoutePlanResponse | null;
  selectedRouteIndex: number | null;
  onSelectRoute: (routeIndex: number) => void;
}

const RISK_COLORS: Record<RiskLevel, string> = {
  Low: '#10b981',
  Moderate: '#eab308',
  High: '#f97316',
  Severe: '#ef4444',
  'No Travel': '#9333ea',
};

function FitBounds({ coordinates }: { coordinates: [number, number][] }) {
  const map = useMap();
  useEffect(() => {
    if (coordinates.length > 0) {
      const bounds = L.latLngBounds(coordinates);
      map.fitBounds(bounds, { padding: [40, 40] });
    }
  }, [map, coordinates]);
  return null;
}

export function RouteMap({ data, selectedRouteIndex, onSelectRoute }: RouteMapProps) {
  const [hourOffset, setHourOffset] = useState(0);
  const [showHeatmap, setShowHeatmap] = useState(true);

  useEffect(() => {
    setHourOffset(0);
  }, [data]);

  const allCoords = useMemo(() => {
    if (!data) return [];
    return data.routes.flatMap((r) => r.coordinates);
  }, [data]);

  const selectedRoute = useMemo(() => {
    if (!data) return null;
    return (
      data.routes.find((r) => r.route_index === selectedRouteIndex) ??
      data.routes[0] ??
      null
    );
  }, [data, selectedRouteIndex]);

  const currentFrame = data?.heatmap_frames?.[hourOffset] ?? null;

  return (
    <div className="flex flex-col h-full min-h-[560px] bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
      {data && (
        <div className="px-4 py-2.5 bg-slate-50 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3 flex-1 min-w-[260px]">
            <label className="flex items-center gap-1.5 text-xs font-medium text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={showHeatmap}
                onChange={(e) => setShowHeatmap(e.target.checked)}
                className="rounded border-slate-300 text-blue-600"
              />
              Weather Heatmap
            </label>

            <input
              type="range"
              min={0}
              max={Math.max((data.heatmap_frames?.length ?? 1) - 1, 0)}
              value={hourOffset}
              onChange={(e) => setHourOffset(Number(e.target.value))}
              className="flex-1 accent-blue-600 cursor-pointer"
            />

            <span className="text-xs font-semibold text-slate-700 whitespace-nowrap">
              +{hourOffset}h
              {currentFrame && (
                <span className="font-normal text-slate-500 ml-1.5">
                  ({new Date(currentFrame.timestamp).toLocaleString([], {
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit',
                  })})
                </span>
              )}
            </span>
          </div>

          <div className="flex items-center gap-2 text-[11px] text-slate-600">
            {(Object.entries(RISK_COLORS) as [RiskLevel, string][]).map(([level, color]) => (
              <span key={level} className="flex items-center gap-1">
                <span
                  className="inline-block w-2.5 h-2.5 rounded-full"
                  style={{ backgroundColor: color }}
                />
                {level}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="flex-1 relative min-h-[500px]">
        <MapContainer
          center={[39.8283, -98.5795]}
          zoom={4}
          className="h-full w-full min-h-[500px] z-0"
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          {allCoords.length > 0 && <FitBounds coordinates={allCoords} />}

          {data?.routes.map((route) => {
            const isSelected = route.route_index === selectedRoute?.route_index;
            return (
              <Polyline
                key={route.route_index}
                positions={route.coordinates}
                pathOptions={{
                  color: isSelected
                    ? route.is_recommended
                      ? '#059669'
                      : '#2563eb'
                    : '#94a3b8',
                  weight: isSelected ? 5 : 3,
                  opacity: isSelected ? 0.9 : 0.55,
                }}
                eventHandlers={{
                  click: () => onSelectRoute(route.route_index),
                }}
              />
            );
          })}

          {selectedRoute?.checkpoints.map((cp) => (
            <CircleMarker
              key={cp.index}
              center={[cp.lat, cp.lon]}
              radius={6}
              pathOptions={{
                color: '#ffffff',
                weight: 1.5,
                fillColor: RISK_COLORS[cp.risk_level],
                fillOpacity: 0.95,
              }}
            >
              <Popup>
                <div className="text-xs space-y-1 min-w-[160px]">
                  <div className="font-semibold text-slate-800">
                    Checkpoint #{cp.index} ({cp.distance_miles} mi)
                  </div>
                  <div>
                    Risk:{' '}
                    <strong style={{ color: RISK_COLORS[cp.risk_level] }}>
                      {cp.risk_level}
                    </strong>
                  </div>
                  <div className="text-slate-600">
                    ETA: {new Date(cp.eta).toLocaleString([], {
                      month: 'short',
                      day: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </div>
                  <div className="pt-1 border-t border-slate-200 text-slate-700">
                    Wind: {cp.weather.wind_mph} mph
                    <br />
                    Rain: {cp.weather.rain_in_hr} in/hr
                    <br />
                    Snow: {cp.weather.snow_in_hr} in/hr
                  </div>
                </div>
              </Popup>
            </CircleMarker>
          ))}

          {currentFrame && (
            <HeatmapLayer points={currentFrame.points} visible={showHeatmap} />
          )}
        </MapContainer>
      </div>
    </div>
  );
}
