import sys
import os

# Lets pytest find transform.py, which lives one folder up from tests/
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from transform import clean_asteroid


def make_fake_asteroid(diameter_min=0.1, diameter_max=0.5,
                        velocity=50000.0, miss_distance=1000000.0,
                        hazardous=False):
    """Builds a fake asteroid dict shaped like NASA's real API response,
    so tests don't depend on real data existing."""
    return {
        "name": "Test Asteroid",
        "is_potentially_hazardous_asteroid": hazardous,
        "estimated_diameter": {
            "kilometers": {
                "estimated_diameter_min": diameter_min,
                "estimated_diameter_max": diameter_max
            }
        },
        "close_approach_data": [{
            "close_approach_date": "2026-01-01",
            "relative_velocity": {"kilometers_per_hour": str(velocity)},
            "miss_distance": {"kilometers": str(miss_distance)}
        }]
    }


def test_valid_row_passes():
    """A normal, valid asteroid should be kept and cleaned correctly."""
    asteroid = make_fake_asteroid()
    result = clean_asteroid(asteroid)

    assert result is not None
    assert result["name"] == "Test Asteroid"
    assert result["diameter_min_km"] == 0.1


def test_missing_diameter_is_dropped():
    """An asteroid with a missing diameter should return None, not crash."""
    asteroid = make_fake_asteroid(diameter_min=None)
    result = clean_asteroid(asteroid)

    assert result is None


def test_negative_velocity_is_dropped():
    """A physically impossible negative velocity should be rejected."""
    asteroid = make_fake_asteroid(velocity=-500)
    result = clean_asteroid(asteroid)

    assert result is None


def test_diameter_min_greater_than_max_is_dropped():
    """If min diameter is somehow bigger than max, that's invalid data."""
    asteroid = make_fake_asteroid(diameter_min=5.0, diameter_max=1.0)
    result = clean_asteroid(asteroid)

    assert result is None


def test_zero_miss_distance_is_dropped():
    """A miss distance of exactly zero is not physically realistic and
    should be filtered out."""
    asteroid = make_fake_asteroid(miss_distance=0)
    result = clean_asteroid(asteroid)

    assert result is None