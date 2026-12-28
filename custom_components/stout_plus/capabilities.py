"""Derive boiler capabilities from the values reported by its local API."""

from __future__ import annotations

import re
from typing import Any


def extract_number(value: Any) -> float | None:
    """Return the first number in an API value, accepting a decimal comma."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = re.search(r"-?\d+(?:[.,]\d+)?", str(value))
    if match is None:
        return None
    return float(match.group(0).replace(",", "."))


def power_step_kw(data: dict[str, Any] | None) -> float | None:
    """Return the rated power of one heating stage."""
    if not data:
        return None
    full_power = extract_number(data.get("FullPwr_str"))
    levels = extract_number(data.get("PowerLevels_str"))
    if full_power is None or levels is None or full_power <= 0 or levels <= 0:
        return None
    return full_power / levels


def power_limit_options(data: dict[str, Any] | None) -> tuple[str, ...]:
    """Return selectable day/night power limits in kW for this boiler.

    Stout Plus 9 kW reports six 1.5 kW stages, while the 12 kW version
    reports six 2 kW stages.  Deriving the list from the device avoids
    assuming either model.
    """
    if not data:
        return ()
    full_power = extract_number(data.get("FullPwr_str"))
    levels = extract_number(data.get("PowerLevels_str"))
    if full_power is None or levels is None or full_power <= 0 or levels <= 0:
        return ()
    step = full_power / levels
    return tuple(f"{step * index:.1f}" for index in range(1, int(levels) + 1))


def power_limit_current(
    data: dict[str, Any] | None, active_levels_key: str
) -> str | None:
    """Return the current day/night power limit in kW."""
    if not data:
        return None
    full_power = extract_number(data.get("FullPwr_str"))
    levels = extract_number(data.get("PowerLevels_str"))
    active = extract_number(data.get(active_levels_key))
    if (
        full_power is None
        or levels is None
        or active is None
        or full_power <= 0
        or levels <= 0
        or active <= 0
        or active > levels
    ):
        return None
    return f"{full_power / levels * active:.1f}"


def boiler_temperature_limits(
    data: dict[str, Any] | None,
) -> tuple[float, float]:
    """Return the heat-carrier temperature range reported by the boiler."""
    minimum = 15.0
    maximum = 85.0
    if not data:
        return minimum, maximum
    reported_minimum = extract_number(data.get("MinWarmCarrier"))
    reported_maximum = extract_number(data.get("MaxWarmCarrier"))
    if reported_minimum is not None and reported_minimum > 0:
        minimum = reported_minimum
    if reported_maximum is not None and reported_maximum > minimum:
        maximum = reported_maximum
    return minimum, maximum
