from __future__ import annotations

from fastbox.domain.value_objects.location import Location


def test_distance_to_same_point_is_zero() -> None:
    loc = Location(x=10, y=20)
    assert loc.distance_to(loc) == 0


def test_distance_uses_pythagoras() -> None:
    a = Location(x=0, y=0)
    b = Location(x=3, y=4)
    assert a.distance_to(b) == 5
    assert b.distance_to(a) == 5
