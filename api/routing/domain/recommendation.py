from collections.abc import Callable, Sequence
from dataclasses import dataclass

from routing.domain.models import Checkpoint, Recommendation, RiskLevel, Route, RouteSummary

MILES_PRECISION = 1
AVERAGE_RISK_PRECISION = 2


def summarize_route(route: Route, checkpoints: Sequence[Checkpoint]) -> RouteSummary:
    miles_by_level = {level: 0.0 for level in RiskLevel}
    for checkpoint in checkpoints:
        miles_by_level[checkpoint.level] += checkpoint.position.covered_miles
    covered_total = sum(miles_by_level.values())
    weighted_score = sum(int(level) * miles for level, miles in miles_by_level.items())
    return RouteSummary(
        route_name=route.name,
        distance_miles=route.distance_miles,
        travel_time_seconds=route.travel_time_seconds,
        miles_by_level=miles_by_level,
        average_risk=weighted_score / covered_total if covered_total > 0 else 0.0,
    )


@dataclass(frozen=True)
class RankingFactor:
    name: str
    value: Callable[[RouteSummary], float]
    describe: Callable[[RouteSummary, RouteSummary], str]


def _miles_factor(level: RiskLevel) -> RankingFactor:
    def value(summary: RouteSummary) -> float:
        return round(summary.miles_at(level), MILES_PRECISION)

    def describe(best: RouteSummary, runner_up: RouteSummary) -> str:
        return (
            f"{best.route_name} has the fewest {level.label} miles "
            f"({value(best):.1f} mi vs {value(runner_up):.1f} mi on {runner_up.route_name})."
        )

    return RankingFactor(f"{level.key}Miles", value, describe)


def _average_risk(summary: RouteSummary) -> float:
    return round(summary.average_risk, AVERAGE_RISK_PRECISION)


def _describe_average_risk(best: RouteSummary, runner_up: RouteSummary) -> str:
    return (
        f"{best.route_name} has the lowest average risk "
        f"({_average_risk(best):.2f} vs {_average_risk(runner_up):.2f} on {runner_up.route_name})."
    )


def _travel_minutes(summary: RouteSummary) -> float:
    return round(summary.travel_time_seconds / 60)


def _describe_travel_time(best: RouteSummary, runner_up: RouteSummary) -> str:
    minutes_saved = int(_travel_minutes(runner_up) - _travel_minutes(best))
    return (
        f"Weather risk is the same, and {best.route_name} is {minutes_saved} min faster "
        f"than {runner_up.route_name}."
    )


RANKING_FACTORS = (
    _miles_factor(RiskLevel.NO_TRAVEL),
    _miles_factor(RiskLevel.SEVERE),
    _miles_factor(RiskLevel.HIGH),
    RankingFactor("averageRisk", _average_risk, _describe_average_risk),
    RankingFactor("travelTime", _travel_minutes, _describe_travel_time),
)


def ranking_key(summary: RouteSummary) -> tuple[float, ...]:
    return tuple(factor.value(summary) for factor in RANKING_FACTORS)


def rank_routes(summaries: Sequence[RouteSummary]) -> list[RouteSummary]:
    return sorted(summaries, key=ranking_key)


def _explain(best: RouteSummary, runner_up: RouteSummary | None) -> tuple[str, str]:
    if runner_up is None:
        return "onlyRoute", f"{best.route_name} is the only route found for this trip."
    for factor in RANKING_FACTORS:
        if factor.value(best) != factor.value(runner_up):
            return factor.name, factor.describe(best, runner_up)
    return "tie", f"{best.route_name} and {runner_up.route_name} are equal on risk and time."


def recommend_route(summaries: Sequence[RouteSummary]) -> Recommendation:
    if not summaries:
        raise ValueError("At least one route is needed to make a recommendation.")
    ranked = rank_routes(summaries)
    best = ranked[0]
    runner_up = ranked[1] if len(ranked) > 1 else None
    deciding_factor, reason = _explain(best, runner_up)
    is_safe = round(best.miles_at(RiskLevel.NO_TRAVEL), MILES_PRECISION) == 0
    if not is_safe:
        reason = (
            f"No safe route for this departure. {best.route_name} is the least bad option. {reason}"
        )
    return Recommendation(
        route_name=best.route_name,
        reason=reason,
        deciding_factor=deciding_factor,
        is_safe=is_safe,
    )
