"""Happy path tests for booking.py (pytest)."""

import sys
from pathlib import Path

import pytest

# Make booking.py (one directory up) importable when running `pytest tests/ -v`.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from booking import (  # noqa: E402
    apply_seasonal_discount,
    calculate_final_price,
    calculate_total_price,
)


def test_calculate_total_price_returns_correct_value() -> None:
    """100 per person per night * 3 nights * 2 guests = 600."""
    assert calculate_total_price(100.0, 3, 2) == 600.0


def test_calculate_total_price_raises_value_error_for_zero_nights_and_guests() -> None:
    """Zero nights and zero guests is not a valid booking."""
    with pytest.raises(ValueError):
        calculate_total_price(100.0, 0, 0)


def test_calculate_total_price_accepts_minimum_valid_nights_and_guests() -> None:
    """Boundary: 1 night and 1 guest is the smallest valid booking."""
    assert calculate_total_price(100.0, 1, 1) == 100.0


@pytest.mark.parametrize(
    "base_price, nights, guests",
    [
        (-100.0, 3, 2),   # negative price
        (100.0, -3, 2),   # negative nights
        (100.0, 3, -2),   # negative guests
        (100.0, 0, 2),    # zero nights
        (100.0, 3, 0),    # zero guests
        (-100.0, -3, 2),  # two negatives must not cancel out
    ],
)
def test_calculate_total_price_raises_value_error_for_invalid_input(
    base_price: float, nights: int, guests: int
) -> None:
    """Invalid price, nights, or guests must raise ValueError."""
    with pytest.raises(ValueError):
        calculate_total_price(base_price, nights, guests)


def test_apply_seasonal_discount_returns_correct_value_for_january() -> None:
    """January has a 15% discount, so 1000.00 becomes 850.00."""
    assert apply_seasonal_discount(1000.0, 1) == 850.0


def test_calculate_final_price_returns_correct_value() -> None:
    """600 subtotal, 15% January discount -> 510, plus 20% French tax -> 612."""
    assert calculate_final_price(100.0, 3, 2, 1, "france") == 612.0


def test_calculate_final_price_with_no_discount_month() -> None:
    """July has no discount: 600 plus 8% US tax -> 648."""
    assert calculate_final_price(100.0, 3, 2, 7, "usa") == 648.0


def test_calculate_final_price_accepts_minimum_valid_booking() -> None:
    """Boundary: 1 night, 1 guest in December (10% off), Japan (10% tax)."""
    assert calculate_final_price(100.0, 1, 1, 12, "japan") == 99.0


def test_calculate_final_price_is_case_insensitive_for_country() -> None:
    """Country names in any case resolve to the same tax rate."""
    assert calculate_final_price(100.0, 1, 1, 12, "JAPAN") == 99.0


def test_calculate_final_price_accepts_zero_base_price() -> None:
    """Boundary: a free stay has a final price of zero."""
    assert calculate_final_price(0.0, 3, 2, 1, "france") == 0.0


@pytest.mark.parametrize("month", [0, 13, -1])
def test_calculate_final_price_raises_value_error_for_invalid_month(
    month: int,
) -> None:
    """Months outside 1-12 must raise ValueError, not KeyError."""
    with pytest.raises(ValueError):
        calculate_final_price(100.0, 3, 2, month, "france")


def test_calculate_final_price_raises_value_error_for_unknown_country() -> None:
    """A country with no tax rate must raise ValueError."""
    with pytest.raises(ValueError):
        calculate_final_price(100.0, 3, 2, 1, "atlantis")


@pytest.mark.parametrize(
    "base_price, nights, guests",
    [
        (-100.0, 3, 2),  # negative price
        (100.0, 0, 2),   # zero nights
        (100.0, 3, 0),   # zero guests
    ],
)
def test_calculate_final_price_raises_value_error_for_invalid_booking(
    base_price: float, nights: int, guests: int
) -> None:
    """Invalid price, nights, or guests must raise ValueError."""
    with pytest.raises(ValueError):
        calculate_final_price(base_price, nights, guests, 1, "france")
