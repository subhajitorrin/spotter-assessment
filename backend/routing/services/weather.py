from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from django.core.cache import cache

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

_session = requests.Session()
_retry = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
)
_session.mount("https://", HTTPAdapter(max_retries=_retry))


class WeatherError(Exception):
    """Raised when weather data cannot be fetched."""


def fetch_hourly_weather(lat: float, lon: float) -> dict:
    """Fetch 48+ hours of hourly wind, rain, and snow from Open-Meteo, cached by ~0.1 deg grid."""
    grid_lat = round(lat, 1)
    grid_lon = round(lon, 1)
    cache_key = f"weather:{grid_lat}:{grid_lon}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        response = _session.get(
            OPEN_METEO_URL,
            params={
                "latitude": grid_lat,
                "longitude": grid_lon,
                "hourly": "wind_speed_10m,rain,snowfall",
                "wind_speed_unit": "mph",
                "precipitation_unit": "inch",
                "forecast_days": 3,
                "timezone": "UTC",
            },
            timeout=25,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherError(f"Weather service error: {exc}") from exc

    hourly = response.json().get("hourly", {})
    times = hourly.get("time", [])
    winds = hourly.get("wind_speed_10m", [])
    rains = hourly.get("rain", [])
    snows = hourly.get("snowfall", [])

    parsed_times = [
        datetime.fromisoformat(t).replace(tzinfo=timezone.utc) for t in times
    ]
    data = {
        "times": parsed_times,
        "wind_mph": winds,
        "rain_in_hr": rains,
        "snow_in_hr": snows,
    }
    cache.set(cache_key, data, timeout=900)
    return data


def get_weather_at_eta(hourly_data: dict, eta: datetime) -> dict:
    """Return weather conditions at the forecast hour closest to `eta`."""
    times = hourly_data.get("times", [])
    if not times:
        return {"wind_mph": 0.0, "rain_in_hr": 0.0, "snow_in_hr": 0.0}

    eta_utc = eta.astimezone(timezone.utc) if eta.tzinfo else eta.replace(tzinfo=timezone.utc)
    closest_idx = min(
        range(len(times)),
        key=lambda i: abs((times[i] - eta_utc).total_seconds()),
    )

    return {
        "wind_mph": round(float(hourly_data["wind_mph"][closest_idx] or 0.0), 1),
        "rain_in_hr": round(float(hourly_data["rain_in_hr"][closest_idx] or 0.0), 2),
        "snow_in_hr": round(float(hourly_data["snow_in_hr"][closest_idx] or 0.0), 2),
    }


def fetch_weather_batch(coords: list[tuple[float, float]]) -> dict[tuple[float, float], dict]:
    """Fetch hourly weather for unique 0.1-deg grid cells in parallel."""
    unique_grids = list({(round(lat, 1), round(lon, 1)) for lat, lon in coords})
    if not unique_grids:
        return {}

    results: dict[tuple[float, float], dict] = {}
    with ThreadPoolExecutor(max_workers=6) as executor:
        futures = {
            grid: executor.submit(fetch_hourly_weather, grid[0], grid[1])
            for grid in unique_grids
        }
        for grid, future in futures.items():
            results[grid] = future.result()
    return results
