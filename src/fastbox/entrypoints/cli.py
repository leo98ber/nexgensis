from __future__ import annotations

from fastbox.config.container import build_simulate_delivery_day_use_case
from fastbox.config.settings import AppSettings


def main() -> None:
    settings = AppSettings()
    use_case = build_simulate_delivery_day_use_case(settings)

    initial_state = use_case.initialize()

    print("=====> WAREHOUSES")
    for warehouse in initial_state.warehouses:
        print(f"- {warehouse.id}: ({warehouse.location.x}, {warehouse.location.y})")

    print("\n=====> AGENTS (INITIAL STATE)")
    for agent in initial_state.agents:
        print(
            f"- {agent.id}: position=({agent.current_location.x}, {agent.current_location.y}), "
            f"packages_delivered={len(agent.packages_delivered)}, total_distance={agent.total_distance}"
        )

    print("\n=====> PENDING PACKAGES")
    for package in initial_state.pending_packages:
        print(
            f"- {package.id}: warehouse={package.warehouse_id}, "
            f"destination=({package.destination.x}, {package.destination.y}), delivered={package.delivered}"
        )

    print("\n=====> DELIVERIES BY AGENT (INITIAL)")
    for agent_id, deliveries in initial_state.deliveries_by_agent.items():
        print(f"- {agent_id}: {len(deliveries)} deliveries recorded")

    assignments = use_case.assign_first_phase(initial_state)

    print("\n=====> FIRST ASSIGNMENT (PACKAGES PER AGENT)")
    for agent in initial_state.agents:
        assigned_packages = assignments.get(agent.id, [])
        assigned_ids = ", ".join(package.id for package in assigned_packages) or "none"
        print(
            f"- {agent.id}: {len(assigned_packages)} packages assigned -> [{assigned_ids}]"
        )


if __name__ == "__main__":  # pragma: no cover
    main()
