import { useState } from 'react';
import { fetchRoutePlan } from './api/routes';
import { RouteForm } from './components/RouteForm';
import { RouteMap } from './components/RouteMap';
import { RouteSummaryCard } from './components/RouteSummaryCard';
import type { RoutePlanRequest, RoutePlanResponse } from './types/routing';

export function App() {
  const [data, setData] = useState<RoutePlanResponse | null>(null);
  const [selectedRouteIndex, setSelectedRouteIndex] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (payload: RoutePlanRequest) => {
    setLoading(true);
    setError(null);
    try {
      const result = await fetchRoutePlan(payload);
      setData(result);
      setSelectedRouteIndex(
        result.recommended_route_index ?? result.routes[0]?.route_index ?? null
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An unexpected error occurred.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100 flex flex-col">
      <header className="bg-slate-900 text-white px-6 py-3 flex items-center justify-between shadow">
        <div className="flex items-center gap-2.5">
          <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" />
          <h1 className="text-lg font-bold tracking-tight">
            Spotter — Weather-Aware Truck Routing
          </h1>
        </div>
        <span className="text-xs text-slate-400">0–48h Forecast &amp; Load Risk</span>
      </header>

      <main className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-4 p-4 max-w-[1600px] w-full mx-auto">
        <aside className="lg:col-span-4 space-y-4 overflow-y-auto">
          <RouteForm onSubmit={handleSubmit} loading={loading} error={error} />

          {data && (
            <div className="space-y-2.5">
              <div className="flex items-center justify-between px-1">
                <h2 className="text-sm font-semibold text-slate-700">
                  Route Options ({data.routes.length})
                </h2>
                <span className="text-xs text-slate-500">
                  Load: {data.load_weight.toLocaleString()} lb
                </span>
              </div>

              {data.routes.map((route) => (
                <RouteSummaryCard
                  key={route.route_index}
                  route={route}
                  selected={selectedRouteIndex === route.route_index}
                  onSelect={() => setSelectedRouteIndex(route.route_index)}
                />
              ))}
            </div>
          )}
        </aside>

        <section className="lg:col-span-8">
          <RouteMap
            data={data}
            selectedRouteIndex={selectedRouteIndex}
            onSelectRoute={setSelectedRouteIndex}
          />
        </section>
      </main>
    </div>
  );
}

export default App;
