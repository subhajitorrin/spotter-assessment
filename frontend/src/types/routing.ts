export type RiskLevel = 'Low' | 'Moderate' | 'High' | 'Severe' | 'No Travel';

export interface WeatherData {
  wind_mph: number;
  rain_in_hr: number;
  snow_in_hr: number;
}

export interface Checkpoint {
  index: number;
  lat: number;
  lon: number;
  distance_miles: number;
  eta: string;
  weather: WeatherData;
  risk_level: RiskLevel;
  risk_score: number;
}

export interface RouteSummary {
  miles_by_level: Record<RiskLevel, number>;
  severe_and_no_travel_miles: number;
  high_miles: number;
  average_risk_score: number;
  duration_seconds: number;
  distance_miles: number;
}

export interface RouteOption {
  route_index: number;
  distance_miles: number;
  duration_seconds: number;
  coordinates: [number, number][];
  checkpoints: Checkpoint[];
  summary: RouteSummary;
  is_recommended: boolean;
}

export interface HeatmapFrame {
  hour_offset: number;
  timestamp: string;
  points: [number, number, number][];
}

export interface RoutePlanResponse {
  origin: { lat: number; lon: number; display_name: string };
  destination: { lat: number; lon: number; display_name: string };
  interval_miles: number;
  load_weight: number;
  departure_time: string;
  recommended_route_index: number | null;
  routes: RouteOption[];
  heatmap_frames: HeatmapFrame[];
}

export interface RoutePlanRequest {
  origin: string;
  destination: string;
  departure_time: string;
  load_weight: number;
  interval_miles: 10 | 25 | 50;
}
