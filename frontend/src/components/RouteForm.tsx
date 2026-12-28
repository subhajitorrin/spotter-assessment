import { useState, type FormEvent } from 'react';
import type { RoutePlanRequest } from '../types/routing';

interface RouteFormProps {
  onSubmit: (payload: RoutePlanRequest) => void;
  loading: boolean;
  error: string | null;
}

function defaultDepartureLocal(): string {
  const now = new Date();
  now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
  return now.toISOString().slice(0, 16);
}

export function RouteForm({ onSubmit, loading, error }: RouteFormProps) {
  const [origin, setOrigin] = useState('Chicago, IL');
  const [destination, setDestination] = useState('Indianapolis, IN');
  const [departureLocal, setDepartureLocal] = useState(defaultDepartureLocal);
  const [loadWeight, setLoadWeight] = useState('35000');
  const [intervalMiles, setIntervalMiles] = useState<10 | 25 | 50>(25);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const isoTime = new Date(departureLocal).toISOString();
    onSubmit({
      origin,
      destination,
      departure_time: isoTime,
      load_weight: Number(loadWeight) || 0,
      interval_miles: intervalMiles,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-3 bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
      <h2 className="text-base font-semibold text-slate-800">Trip Details</h2>

      <div>
        <label className="block text-xs font-medium text-slate-600 mb-1">Origin</label>
        <input
          type="text"
          required
          value={origin}
          onChange={(e) => setOrigin(e.target.value)}
          placeholder="e.g., Chicago, IL"
          className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm focus:border-blue-500 focus:outline-none"
        />
      </div>

      <div>
        <label className="block text-xs font-medium text-slate-600 mb-1">Destination</label>
        <input
          type="text"
          required
          value={destination}
          onChange={(e) => setDestination(e.target.value)}
          placeholder="e.g., Indianapolis, IN"
          className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm focus:border-blue-500 focus:outline-none"
        />
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">Departure</label>
          <input
            type="datetime-local"
            required
            value={departureLocal}
            onChange={(e) => setDepartureLocal(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-2 py-1.5 text-xs focus:border-blue-500 focus:outline-none"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">Load Weight (lb)</label>
          <input
            type="number"
            min={0}
            step={500}
            required
            value={loadWeight}
            onChange={(e) => setLoadWeight(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm focus:border-blue-500 focus:outline-none"
          />
        </div>
      </div>

      <div>
        <label className="block text-xs font-medium text-slate-600 mb-1">Checkpoint Interval</label>
        <div className="grid grid-cols-3 gap-2">
          {([10, 25, 50] as const).map((val) => (
            <button
              key={val}
              type="button"
              onClick={() => setIntervalMiles(val)}
              className={`py-1.5 rounded-lg text-xs font-medium border transition ${
                intervalMiles === val
                  ? 'bg-blue-600 text-white border-blue-600'
                  : 'bg-slate-50 text-slate-700 border-slate-300 hover:bg-slate-100'
              }`}
            >
              {val} mi
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 border border-red-200 p-2.5 text-xs text-red-700">
          {error}
        </div>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-lg bg-blue-600 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50 transition cursor-pointer"
      >
        {loading ? 'Analyzing Routes & Weather...' : 'Find Safest Route'}
      </button>
    </form>
  );
}
