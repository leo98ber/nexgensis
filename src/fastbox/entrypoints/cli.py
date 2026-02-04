from __future__ import annotations

from fastbox.config.container import build_initialize_simulation_use_case
from fastbox.config.settings import AppSettings


def main() -> None:
    settings = AppSettings.from_env()
    init_use_case = build_initialize_simulation_use_case(settings)

    state = init_use_case.execute()

    print("=== FastBox Initialization ===")
    print(f"Warehouses: {len(state.warehouses)}")
    print(f"Agents: {len(state.agents)}")
    print(f"Pending packages: {len(state.pending_packages)}")
    print(f"Deliveries registry initialized for agents: {list(state.deliveries_by_agent.keys())}")


if __name__ == "__main__":  # pragma: no cover
    main()
