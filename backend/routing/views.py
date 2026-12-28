from datetime import datetime, timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .services.checkpoints import sample_checkpoints
from .services.geocoding import GeocodingError, geocode_location
from .services.recommendation import (
    build_heatmap_frames,
    recommend_best_route,
    summarize_route_risk,
)
from .services.risk import evaluate_checkpoint_risk
from .services.routing_service import RoutingError, fetch_routes
from .services.weather import WeatherError, fetch_hourly_weather, fetch_weather_batch, get_weather_at_eta

ALLOWED_INTERVALS = {10, 25, 50}


def _parse_departure_time(raw_value: str | None) -> datetime:
    if not raw_value:
        return datetime.now(timezone.utc)
    parsed = datetime.fromisoformat(raw_value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


@api_view(["GET"])
def health_check(request):
    """Simple health check endpoint for root URL."""
    return Response({"status": "ok", "service": "spotter-weather-routing"})


@api_view(["POST"])
def plan_routes(request):
    """Geocode origin/destination, fetch 3 routes, score weather risk, recommend best route, and build 0-48h heatmap."""
    origin_query = request.data.get("origin", "")
    dest_query = request.data.get("destination", "")

    if not origin_query or not dest_query:
        return Response(
            {"error": "Both 'origin' and 'destination' are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        interval_miles = int(request.data.get("interval_miles", 25))
    except (TypeError, ValueError):
        return Response(
            {"error": "'interval_miles' must be 10, 25, or 50."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if interval_miles not in ALLOWED_INTERVALS:
        return Response(
            {"error": "'interval_miles' must be 10, 25, or 50."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        load_weight_lb = float(request.data.get("load_weight", 0))
    except (TypeError, ValueError):
        return Response(
            {"error": "'load_weight' must be a valid number."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        departure_time = _parse_departure_time(request.data.get("departure_time"))
    except ValueError:
        return Response(
            {"error": "Invalid 'departure_time' format. Use ISO 8601."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        origin = geocode_location(origin_query)
        destination = geocode_location(dest_query)
        routes = fetch_routes(origin, destination)

        all_coords: list[tuple[float, float]] = []
        for route in routes:
            route["checkpoints"] = sample_checkpoints(
                coordinates=route["coordinates"],
                total_distance_miles=route["distance_miles"],
                total_duration_seconds=route["duration_seconds"],
                departure_time=departure_time,
                interval_miles=interval_miles,
            )
            all_coords.extend((cp["lat"], cp["lon"]) for cp in route["checkpoints"])

        # Pre-fetch all unique grid-cell weather forecasts in parallel (populates cache)
        fetch_weather_batch(all_coords)

        for route in routes:
            checkpoints = route["checkpoints"]
            for cp in checkpoints:
                hourly = fetch_hourly_weather(cp["lat"], cp["lon"])
                eta = datetime.fromisoformat(cp["eta"])
                weather = get_weather_at_eta(hourly, eta)
                risk = evaluate_checkpoint_risk(weather, load_weight_lb)
                cp["weather"] = weather
                cp["risk_level"] = risk["risk_level"]
                cp["risk_score"] = risk["risk_score"]

            route["checkpoints"] = checkpoints
            route["summary"] = summarize_route_risk(
                checkpoints,
                route["distance_miles"],
                route["duration_seconds"],
            )

        recommended_route_index = recommend_best_route(routes)
        heatmap_frames = build_heatmap_frames(routes, load_weight_lb, departure_time)
    except (GeocodingError, RoutingError, WeatherError) as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as exc:
        return Response(
            {"error": f"Server error: {exc}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response({
        "origin": origin,
        "destination": destination,
        "interval_miles": interval_miles,
        "load_weight": load_weight_lb,
        "departure_time": departure_time.isoformat(),
        "recommended_route_index": recommended_route_index,
        "routes": routes,
        "heatmap_frames": heatmap_frames,
    })
