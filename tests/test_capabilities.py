"""Tests for capability detection from boiler API values."""

from custom_components.stout_plus.capabilities import (
    boiler_temperature_limits,
    extract_number,
    power_limit_current,
    power_limit_options,
    power_step_kw,
)


def test_extract_number_accepts_decimal_comma_and_html() -> None:
    """Numbers are extracted from plain values and HTML fragments."""
    assert extract_number("12.0") == 12.0
    assert extract_number("0,4") == 0.4
    assert extract_number("<p>Максимальная, °C: 56.0</p>") == 56.0
    assert extract_number("") is None
    assert extract_number(None) is None


def test_twelve_kilowatt_power_limits() -> None:
    """A 12 kW boiler has six 2 kW stages and 10 kW current limits."""
    data = {
        "FullPwr_str": "12.0",
        "PowerLevels_str": "6",
        "amountActiveLevelsPerDay": "5",
        "amountActiveLevelsAtNight": "5",
    }
    assert power_step_kw(data) == 2.0
    assert power_limit_options(data) == (
        "2.0",
        "4.0",
        "6.0",
        "8.0",
        "10.0",
        "12.0",
    )
    assert power_limit_current(data, "amountActiveLevelsPerDay") == "10.0"
    assert power_limit_current(data, "amountActiveLevelsAtNight") == "10.0"


def test_nine_kilowatt_power_limits_are_unchanged() -> None:
    """The original 9 kW model keeps its 1.5 kW steps."""
    data = {
        "FullPwr_str": "9.0",
        "PowerLevels_str": "6",
        "amountActiveLevelsPerDay": "4",
    }
    assert power_step_kw(data) == 1.5
    assert power_limit_options(data) == (
        "1.5",
        "3.0",
        "4.5",
        "6.0",
        "7.5",
        "9.0",
    )
    assert power_limit_current(data, "amountActiveLevelsPerDay") == "6.0"


def test_invalid_power_data_is_ignored() -> None:
    """Incomplete or zero power data does not produce bogus options."""
    assert power_limit_options(None) == ()
    assert power_limit_options({"FullPwr_str": "0.0", "PowerLevels_str": "1"}) == ()
    assert power_limit_current({}, "amountActiveLevelsPerDay") is None
    assert (
        power_limit_current(
            {
                "FullPwr_str": "12.0",
                "PowerLevels_str": "6",
                "amountActiveLevelsPerDay": "7",
            },
            "amountActiveLevelsPerDay",
        )
        is None
    )


def test_temperature_limits_come_from_additional_params() -> None:
    """The boiler-reported flow limits replace the old 15–40°C cap."""
    data = {
        "MinWarmCarrier": "<p>Минимальная, °C: 8.0</p>",
        "MaxWarmCarrier": "<p>Максимальная, °C: 56.0</p>",
    }
    assert boiler_temperature_limits(data) == (8.0, 56.0)
    assert boiler_temperature_limits(None) == (15.0, 85.0)
