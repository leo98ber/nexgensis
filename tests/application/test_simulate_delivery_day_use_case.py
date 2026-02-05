from __future__ import annotations

from fastbox.config.container import build_simulate_delivery_day_use_case
from fastbox.config.settings import AppSettings


def _make_use_case():
    settings = AppSettings()
    return build_simulate_delivery_day_use_case(settings)


def test_initialize_loads_state_from_repositories() -> None:
    use_case = _make_use_case()

    state = use_case.initialize()

    assert state.warehouses
    assert state.agents
    assert state.pending_packages


def test_full_day_simulation_produces_metrics_and_best_agent() -> None:
    use_case = _make_use_case()

    state = use_case.initialize()
    assignments = use_case.assign_first_phase(state)

    deliveries_by_agent = use_case.simulate_second_half(state, assignments)

    # Every delivered package must be marked as delivered
    delivered_packages = [d.package for ds in deliveries_by_agent.values() for d in ds]
    assert delivered_packages
    assert all(p.delivered for p in delivered_packages)

    metrics, best_agent = use_case.compute_metrics(state.agents, deliveries_by_agent)

    assert metrics
    assert set(metrics.keys()) == {agent.id for agent in state.agents}
    if best_agent is not None:
        assert best_agent in metrics
