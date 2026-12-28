from datetime import datetime, timedelta
from .risk import evaluate_checkpoint_risk
from .weather import fetch_hourly_weather, get_weather_at_eta


def summarize_route_risk(
    checkpoints: list[dict],
    total_distance_miles: float,
    total_duration_seconds: int,
) -> dict:
    """Aggregate miles per risk level and average risk score for a route."""
    miles_by_level = {
        "Low": 0.0,
        "Moderate": 0.0,
        "High": 0.0,
        "Severe": 0.0,
        "No Travel": 0.0,
    }

    if not checkpoints:
        return {
            "miles_by_level": miles_by_level,
            "severe_and_no_travel_miles": 0.0,
            "high_miles": 0.0,
            "average_risk_score": 1.0,
            "duration_seconds": total_duration_seconds,
            "distance_miles": total_distance_miles,
        }

    for i, cp in enumerate(checkpoints):
        if i < len(checkpoints) - 1:
            seg_miles = max(checkpoints[i + 1]["distance_miles"] - cp["distance_miles"], 0.0)
        else:
            seg_miles = max(total_distance_miles - cp["distance_miles"], 0.0)
        level = cp.get("risk_level", "Low")
        miles_by_level[level] = round(miles_by_level.get(level, 0.0) + seg_miles, 2)

    avg_score = round(
        sum(cp.get("risk_score", 1) for cp in checkpoints) / len(checkpoints),
        2,
    )
    severe_total = round(miles_by_level["Severe"] + miles_by_level["No Travel"], 2)

    return {
        "miles_by_level": miles_by_level,
        "severe_and_no_travel_miles": severe_total,
        "high_miles": miles_by_level["High"],
        "average_risk_score": avg_score,
        "duration_seconds": total_duration_seconds,
        "distance_miles": total_distance_miles,
    }


def recommend_best_route(routes: list[dict]) -> int | None:
    """Rank routes by Severe miles -> High miles -> Avg risk -> Travel time."""
    if not routes:
        return None

    best = min(
        routes,
        key=lambda r: (
            r["summary"]["severe_and_no_travel_miles"],
            r["summary"]["high_miles"],
            r["summary"]["average_risk_score"],
            r["summary"]["duration_seconds"],
        ),
    )
    for r in routes:
        r["is_recommended"] = r["route_index"] == best["route_index"]
    return best["route_index"]


def build_heatmap_frames(
    routes: list[dict],
    load_weight_lb: float,
    departure_time: datetime,
    hours: int = 48,
) -> list[dict]:
    """Generate 0–48h hourly heatmap points [lat, lon, intensity] along the trip corridor."""
    unique_coords: list[tuple[float, float]] = []
    seen: set[tuple[float, float]] = set()
    for route in routes:
        for cp in route.get("checkpoints", []):
            key = (round(cp["lat"], 1), round(cp["lon"], 1))
            if key not in seen:
                seen.add(key)
                unique_coords.append((cp["lat"], cp["lon"]))

    weather_by_coord = [
        (lat, lon, fetch_hourly_weather(lat, lon)) for lat, lon in unique_coords
    ]

    frames = []
    for hour_offset in range(hours + 1):
        target_time = departure_time + timedelta(hours=hour_offset)
        points = []
        for lat, lon, hourly_data in weather_by_coord:
            weather = get_weather_at_eta(hourly_data, target_time)
            risk = evaluate_checkpoint_risk(weather, load_weight_lb)
            intensity = round(risk["risk_score"] / 5.0, 2)
            points.append([lat, lon, intensity])
        frames.append({
            "hour_offset": hour_offset,
            "timestamp": target_time.isoformat(),
            "points": points,
        })

    return frames
