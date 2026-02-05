from __future__ import annotations

import argparse
import csv
import json

from fastbox.application.ascii_map import build_ascii_map
from fastbox.config.container import build_simulate_delivery_day_use_case
from fastbox.config.settings import (BEST_AGENT_CSV_PATH, REPORT_JSON_PATH,
                                     REPORTS_DIR, AppSettings)

FIRST_HALF_MAX_PACKAGES_PER_AGENT = 1


def run_basic_simulation() -> None:
    print("\n==================== SCENARIO 1: BASIC DAY ====================")

    settings = AppSettings()
    use_case = build_simulate_delivery_day_use_case(settings)
    initial_state = use_case.initialize()

    assignments = use_case.assign_first_phase(initial_state)

    print("\n=====> BASIC ASSIGNMENT (NO MIDDAY AGENT)")
    for agent in initial_state.agents:
        assigned_packages = assignments.get(agent.id, [])
        if assigned_packages:
            details = []
            for package in assigned_packages:
                warehouse = next(
                    w for w in initial_state.warehouses if w.id == package.warehouse_id
                )
                distance = agent.current_location.distance_to(warehouse.location)
                details.append(f"{package.id} (d={distance:.2f})")
            summary = ", ".join(details)
            desc = f"[{summary}]"
        else:
            desc = "no packages assigned"
        print(f"- {agent.id}: {len(assigned_packages)} packages assigned -> {desc}")

    deliveries_by_agent = use_case.simulate_second_half(initial_state, assignments)

    print("\n=====> BASIC DAY DELIVERIES")
    for agent in initial_state.agents:
        deliveries = deliveries_by_agent.get(agent.id, [])
        if not deliveries:
            print(f"- {agent.id}: no deliveries")
            continue

        print(f"- {agent.id}: {len(deliveries)} deliveries")
        for delivery in deliveries:
            print(
                f"    · Package {delivery.package.id} from {delivery.warehouse.id} "
                f"total_distance={float(delivery.distance):.2f}, "
                f"delay={delivery.delay_minutes} min, "
                f"new_position=({delivery.package.destination.x}, {delivery.package.destination.y})"
            )

    metrics, best_agent = use_case.compute_metrics(
        initial_state.agents, deliveries_by_agent
    )

    print("\n=====> BASIC DAY METRICS")
    for agent_id, m in metrics.items():
        print(
            f"- {agent_id}: packages_delivered={m.packages_delivered}, "
            f"total_distance={m.total_distance:.2f}, efficiency={m.efficiency:.2f}, "
            f"total_time={m.total_time:.2f}"
        )

    # Construir diccionario de reporte con el formato especificado
    report_data: dict[str, dict] = {}
    for agent_id, m in metrics.items():
        report_data[agent_id] = {
            "packages_delivered": m.packages_delivered,
            "total_distance": round(m.total_distance, 2),
            "efficiency": round(m.efficiency, 2),
        }

    if best_agent is not None:
        report_data["best_agent"] = best_agent

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_JSON_PATH.write_text(json.dumps(report_data, indent=2), encoding="utf-8")

    # BONUS CSV: exportar solo datos del mejor agente
    if best_agent is not None:
        best = metrics[best_agent]
        with BEST_AGENT_CSV_PATH.open("w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(
                [
                    "agent_id",
                    "packages_delivered",
                    "total_distance",
                    "efficiency",
                    "total_time",
                ]
            )
            writer.writerow(
                [
                    best.agent_id,
                    best.packages_delivered,
                    f"{best.total_distance:.2f}",
                    f"{best.efficiency:.2f}",
                    f"{best.total_time:.2f}",
                ]
            )

    # Mapa ASCII basado en el escenario básico
    ascii_map = build_ascii_map(initial_state, deliveries_by_agent)

    # Salida final
    print("\n=== FastBox Delivery Report ===")
    for agent_id, m in metrics.items():
        print(
            f"Agent {agent_id}: {m.packages_delivered} packages, "
            f"{m.total_distance:.2f} km, efficiency: {m.efficiency:.2f}"
        )

    if best_agent is not None:
        print(f"Best Agent: {best_agent} \u2b50")

    print("\n" + ascii_map + "\n")

    print("Reports saved to:")
    print(f"- {REPORT_JSON_PATH}")
    if BEST_AGENT_CSV_PATH.exists():
        print(f"- {BEST_AGENT_CSV_PATH}")


def run_midday_agent_simulation() -> None:
    print("\n================= SCENARIO 2: MIDDAY AGENT A4 =================")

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
        details = []
        for package in assigned_packages:
            warehouse = next(
                w for w in initial_state.warehouses if w.id == package.warehouse_id
            )
            distance = agent.current_location.distance_to(warehouse.location)
            details.append(f"{package.id} (d={distance:.2f})")

        if details:
            summary = ", ".join(details)
            desc = f"[{summary}]"
        else:
            desc = "no packages assigned"
        print(f"- {agent.id}: {len(assigned_packages)} packages assigned -> {desc}")

    deliveries_by_agent, remaining_assignments = use_case.simulate_first_half(
        initial_state,
        assignments,
        max_packages_per_agent=FIRST_HALF_MAX_PACKAGES_PER_AGENT,
    )

    print("\n=====> FIRST HALF DELIVERIES")
    for agent in initial_state.agents:
        deliveries = deliveries_by_agent.get(agent.id, [])
        if not deliveries:
            print(f"- {agent.id}: no deliveries in first half")
            continue

        print(f"- {agent.id}: {len(deliveries)} deliveries")
        for delivery in deliveries:
            print(
                f"    · Package {delivery.package.id} from {delivery.warehouse.id} "
                f"total_distance={float(delivery.distance):.2f}, "
                f"delay={delivery.delay_minutes} min, "
                f"new_position=({delivery.package.destination.x}, {delivery.package.destination.y})"
            )

    print("\n=====> REMAINING ASSIGNMENTS AFTER FIRST HALF")
    for agent in initial_state.agents:
        remaining = remaining_assignments.get(agent.id, [])
        if remaining:
            remaining_ids = ", ".join(p.id for p in remaining)
            remaining_desc = f"[{remaining_ids}]"
        else:
            remaining_desc = "no packages remaining"
        print(f"- {agent.id}: remaining -> {remaining_desc}")

    new_agent = use_case.add_midday_agent(initial_state)

    print(
        "\n=====> NEW AGENT ARRIVED",
        f"\n- {new_agent.id}: position=({new_agent.current_location.x}, {new_agent.current_location.y})",
        sep="",
    )

    second_assignments = use_case.reassign_remaining_packages(
        initial_state, remaining_assignments
    )

    print("\n=====> SECOND ASSIGNMENT (WITH A4)")
    for agent in initial_state.agents:
        assigned_packages = second_assignments.get(agent.id, [])
        if assigned_packages:
            ids_str = ", ".join(p.id for p in assigned_packages)
            assigned_desc = f"[{ids_str}]"
        else:
            assigned_desc = "no packages assigned"
        print(
            f"- {agent.id}: {len(assigned_packages)} packages assigned -> {assigned_desc}"
        )

    second_deliveries_by_agent = use_case.simulate_second_half(
        initial_state, second_assignments
    )

    print("\n=====> SECOND HALF DELIVERIES")
    for agent in initial_state.agents:
        deliveries = second_deliveries_by_agent.get(agent.id, [])
        if not deliveries:
            print(f"- {agent.id}: no deliveries in second half")
            continue

        print(f"- {agent.id}: {len(deliveries)} deliveries")
        for delivery in deliveries:
            print(
                f"    · Package {delivery.package.id} from {delivery.warehouse.id} "
                f"total_distance={float(delivery.distance):.2f}, "
                f"delay={delivery.delay_minutes} min, "
                f"new_position=({delivery.package.destination.x}, {delivery.package.destination.y})"
            )

    # Métricas del escenario con A4 (primera + segunda mitad)
    combined_deliveries_by_agent = {agent.id: [] for agent in initial_state.agents}
    for agent in initial_state.agents:
        combined_deliveries_by_agent[agent.id].extend(
            deliveries_by_agent.get(agent.id, [])
        )
        combined_deliveries_by_agent[agent.id].extend(
            second_deliveries_by_agent.get(agent.id, [])
        )

    metrics, best_agent = use_case.compute_metrics(
        initial_state.agents, combined_deliveries_by_agent
    )

    print("\n=====> MIDDAY AGENT METRICS")
    for agent_id, m in metrics.items():
        print(
            f"- {agent_id}: packages_delivered={m.packages_delivered}, "
            f"total_distance={m.total_distance:.2f}, efficiency={m.efficiency:.2f}, "
            f"total_time={m.total_time:.2f}"
        )

    if best_agent is not None:
        print(f"\nBest Agent (midday scenario): {best_agent}")


def main() -> None:
    parser = argparse.ArgumentParser(description="FastBox delivery simulator")
    parser.add_argument(
        "--scenario",
        choices=["basic", "midday"],
        default="basic",
        help="Simulation scenario to run (default: basic)",
    )
    args = parser.parse_args()

    if args.scenario == "basic":
        run_basic_simulation()
    elif args.scenario == "midday":
        run_midday_agent_simulation()


if __name__ == "__main__":  # pragma: no cover
    main()
