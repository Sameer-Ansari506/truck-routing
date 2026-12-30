from routing.domain.models import RiskLevel, WeatherSample

HEAVY_LOAD_FOR_HIGH_WIND_LB = 30_000
HEAVY_LOAD_FOR_STRONG_WIND_LB = 40_000


def wind_level(wind_mph: float) -> RiskLevel:
    if wind_mph < 25:
        return RiskLevel.LOW
    if wind_mph < 35:
        return RiskLevel.MODERATE
    if wind_mph < 45:
        return RiskLevel.HIGH
    if wind_mph < 55:
        return RiskLevel.SEVERE
    return RiskLevel.NO_TRAVEL


def rain_level(rain_in_per_hr: float) -> RiskLevel:
    if rain_in_per_hr < 0.10:
        return RiskLevel.LOW
    if rain_in_per_hr < 0.25:
        return RiskLevel.MODERATE
    if rain_in_per_hr < 0.50:
        return RiskLevel.HIGH
    if rain_in_per_hr <= 1.00:
        return RiskLevel.SEVERE
    return RiskLevel.NO_TRAVEL


def snow_level(snow_in_per_hr: float) -> RiskLevel:
    if snow_in_per_hr < 0.5:
        return RiskLevel.LOW
    if snow_in_per_hr < 1.0:
        return RiskLevel.MODERATE
    if snow_in_per_hr < 2.0:
        return RiskLevel.HIGH
    if snow_in_per_hr <= 3.0:
        return RiskLevel.SEVERE
    return RiskLevel.NO_TRAVEL


def wind_level_for_load(wind_mph: float, load_weight_lb: float) -> RiskLevel:
    level = wind_level(wind_mph)
    if level == RiskLevel.SEVERE and load_weight_lb > HEAVY_LOAD_FOR_HIGH_WIND_LB:
        return RiskLevel.NO_TRAVEL
    if level == RiskLevel.HIGH and load_weight_lb > HEAVY_LOAD_FOR_STRONG_WIND_LB:
        return RiskLevel.SEVERE
    return level


def assess_risk(weather: WeatherSample, load_weight_lb: float) -> RiskLevel:
    return max(
        wind_level_for_load(weather.wind_mph, load_weight_lb),
        rain_level(weather.rain_in_per_hr),
        snow_level(weather.snow_in_per_hr),
    )
