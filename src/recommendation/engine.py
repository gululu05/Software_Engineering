"""Core logic of the ski day recommendation engine.

All scores use a scale from 0 to 10.
"""

from snow_conditions import SnowConditionAnalyzer, SnowData
from weather import WeatherForecast

# Points for the ratings of the SnowConditionAnalyzer.
SNOW_RATING_POINTS: dict[str, float] = {
    "Excellent": 10.0,
    "Good": 8.0,
    "Moderate": 5.0,
    "Poor": 2.0,
    "Unknown": 0.0,
}

# WMO weather codes (Open-Meteo) grouped into categories.
WEATHER_GROUPS: dict[str, set[int]] = {
    "sunny": {0, 1},
    "cloudy": {2, 3},
    "fog": {45, 48},
    "rain": {51, 53, 55, 61, 63, 65, 80},
    "snowfall": {71, 73, 75, 77, 85, 86},
    "thunderstorm": {95, 96, 99},
}

# Points per weather group. "thunderstorm" is a veto and has no points.
WEATHER_POINTS: dict[str, float] = {
    "sunny": 10.0,
    "cloudy": 6.0,
    "fog": 3.0,
    "rain": 1.0,
    "snowfall": 4.0,
    "unknown": 0.0,
}


def get_weather_group(weather_code: int | None) -> str:
    """Return the weather group of a WMO weather code.

    Returns "unknown" if the code is None or not in any group.
    """
    for group, codes in WEATHER_GROUPS.items():
        if weather_code in codes:
            return group

    return "unknown"


def ski_conditions_score(snow_data: SnowData | None, forecast: WeatherForecast | None) -> float:
    """Return the snow score (0-10) combining snow conditions and weather.

    A thunderstorm is a veto and always returns 0.
    Otherwise the better of snow points and weather points counts.
    """
    weather_code = forecast.weather_code if forecast is not None else None
    group = get_weather_group(weather_code)

    if group == "thunderstorm":
        return 0.0

    weather_points = WEATHER_POINTS[group]

    rating = str(SnowConditionAnalyzer().evaluate(snow_data)["rating"]) if snow_data is not None else "Unknown"
    snow_points = SNOW_RATING_POINTS.get(rating, 0.0)

    return max(weather_points, snow_points)
