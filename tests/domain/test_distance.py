from __future__ import annotations

from fastbox.domain.value_objects.distance import Distance


def test_distance_float_conversion() -> None:
    d = Distance(12.5)
    assert float(d) == 12.5
