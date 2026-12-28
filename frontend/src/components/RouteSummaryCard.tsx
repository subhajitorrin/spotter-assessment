import type { RiskLevel, RouteOption } from '../types/routing';

interface RouteSummaryCardProps {
  route: RouteOption;
  selected: boolean;
  onSelect: () => void;
}

const RISK_BADGE_STYLES: Record<RiskLevel, string> = {
  Low: 'bg-emerald-100 text-emerald-800',
  Moderate: 'bg-yellow-100 text-yellow-800',
  High: 'bg-orange-100 text-orange-800',
  Severe: 'bg-red-100 text-red-800',
  'No Travel': 'bg-purple-100 text-purple-900',
};

function formatDuration(seconds: number): string {
  const hrs = Math.floor(seconds / 3600);
  const mins = Math.round((seconds % 3600) / 60);
  return hrs > 0 ? `${hrs}h ${mins}m` : `${mins}m`;
}

export function RouteSummaryCard({ route, selected, onSelect }: RouteSummaryCardProps) {
  const { summary } = route;

  return (
    <button
      type="button"
      onClick={onSelect}
      className={`w-full text-left p-3.5 rounded-xl border transition cursor-pointer ${
        selected
          ? 'border-blue-600 bg-blue-50/50 ring-2 ring-blue-500/20'
          : 'border-slate-200 bg-white hover:border-slate-300'
      }`}
    >
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold text-slate-800">
            Route {route.route_index}
          </span>
          {route.is_recommended && (
            <span className="px-2 py-0.5 text-[11px] font-semibold rounded-full bg-emerald-600 text-white">
              Recommended
            </span>
          )}
        </div>
        <span className="text-xs font-medium text-slate-500">
          Avg Risk: {summary.average_risk_score}/5
        </span>
      </div>

      <div className="flex items-center gap-4 text-xs text-slate-600 mb-2.5">
        <span>
          <strong className="text-slate-800">{summary.distance_miles}</strong> mi
        </span>
        <span>
          <strong className="text-slate-800">{formatDuration(summary.duration_seconds)}</strong>
        </span>
        <span>
          <strong className="text-slate-800">{route.checkpoints.length}</strong> checkpoints
        </span>
      </div>

      <div className="flex flex-wrap gap-1.5">
        {(Object.entries(summary.miles_by_level) as [RiskLevel, number][])
          .filter(([, miles]) => miles > 0)
          .map(([level, miles]) => (
            <span
              key={level}
              className={`px-2 py-0.5 rounded text-[11px] font-medium ${RISK_BADGE_STYLES[level]}`}
            >
              {level}: {miles} mi
            </span>
          ))}
      </div>
    </button>
  );
}
