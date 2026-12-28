RISK_LEVELS = ["Low", "Moderate", "High", "Severe", "No Travel"]
RISK_SCORES = {level: idx + 1 for idx, level in enumerate(RISK_LEVELS)}


def _classify_wind(wind_mph: float) -> int:
    if wind_mph >= 55:
        return 4  # No Travel
    if wind_mph >= 45:
        return 3  # Severe
    if wind_mph >= 35:
        return 2  # High
    if wind_mph >= 25:
        return 1  # Moderate
    return 0      # Low


def _classify_rain(rain_in_hr: float) -> int:
    if rain_in_hr > 1.00:
        return 4
    if rain_in_hr >= 0.50:
        return 3
    if rain_in_hr >= 0.25:
        return 2
    if rain_in_hr >= 0.10:
        return 1
    return 0


def _classify_snow(snow_in_hr: float) -> int:
    if snow_in_hr > 3.0:
        return 4
    if snow_in_hr >= 2.0:
        return 3
    if snow_in_hr >= 1.0:
        return 2
    if snow_in_hr >= 0.5:
        return 1
    return 0


def evaluate_checkpoint_risk(weather: dict, load_weight_lb: float) -> dict:
    """Apply weather thresholds and load-weight rules to return risk level and numeric score."""
    wind = weather.get("wind_mph", 0.0)
    rain = weather.get("rain_in_hr", 0.0)
    snow = weather.get("snow_in_hr", 0.0)

    wind_idx = _classify_wind(wind)
    rain_idx = _classify_rain(rain)
    snow_idx = _classify_snow(snow)

    overall_idx = max(wind_idx, rain_idx, snow_idx)

    # Load-weight overrides
    if wind >= 55:
        overall_idx = 4  # No Travel for any load
    elif 45 <= wind < 55 and load_weight_lb > 30000:
        overall_idx = max(overall_idx, 4)  # No Travel
    elif 35 <= wind < 45 and load_weight_lb > 40000:
        overall_idx = max(overall_idx, 3)  # Severe

    level = RISK_LEVELS[overall_idx]
    return {
        "risk_level": level,
        "risk_score": RISK_SCORES[level],
    }
