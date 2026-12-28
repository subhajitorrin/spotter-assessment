import type { RoutePlanRequest, RoutePlanResponse } from '../types/routing';

const rawBaseUrl = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';
const API_BASE_URL = rawBaseUrl.replace(/\/+$/, '');

export async function fetchRoutePlan(payload: RoutePlanRequest): Promise<RoutePlanResponse> {
  const response = await fetch(`${API_BASE_URL}/api/routes/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || 'Failed to fetch routes.');
  }
  return data as RoutePlanResponse;
}
