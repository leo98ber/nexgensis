from __future__ import annotations

import csv
import json
from pathlib import Path

from fastbox.config.container import build_simulate_delivery_day_use_case
from fastbox.config.settings import AppSettings


FIRST_HALF_MAX_PACKAGES_PER_AGENT = 1

BASE_DIR = Path(__file__).resolve().parents[3]
REPORTS_DIR = BASE_DIR / "reports"
REPORT_JSON_PATH = REPORTS_DIR / "report.json"
BEST_AGENT_CSV_PATH = REPORTS_DIR / "best_agent.csv"


def build_ascii_map(initial_state, deliveries_by_agent, width: int = 50, height: int = 25) -> str:
    """Construye un mapa ASCII con bodegas, destinos, agentes y rutas.

    - Eje Y con marcas 0..100 a la izquierda
    - Eje X con marcas 0,25,50,75,100 en la parte inferior
    - Bodegas: "W"
    - Destinos: "*"
    - Agentes: último carácter del id (1,2,3,4)
    - Rutas: líneas simples entre bodega y destino (-, |, /, \)
    """

    # Recopilar todos los puntos para escalar al grid
    xs = [w.location.x for w in initial_state.warehouses]
    ys = [w.location.y for w in initial_state.warehouses]

    for agent in initial_state.agents:
        xs.append(agent.current_location.x)
        ys.append(agent.current_location.y)

    for deliveries in deliveries_by_agent.values():
        for delivery in deliveries:
            xs.append(delivery.package.destination.x)
            ys.append(delivery.package.destination.y)

    max_x = max(xs) if xs else 1
    max_y = max(ys) if ys else 1

    def to_grid(x: float, y: float) -> tuple[int, int]:
        gx = int(x / max_x * (width - 1)) if max_x else 0
        gy = int(y / max_y * (height - 1)) if max_y else 0
        return gx, gy

    grid = [[" "] * width for _ in range(height)]

    # Trazar rutas (bodega -> destino) para cada entrega
    for deliveries in deliveries_by_agent.values():
        for delivery in deliveries:
            wx, wy = delivery.warehouse.location.x, delivery.warehouse.location.y
            dx, dy = delivery.package.destination.x, delivery.package.destination.y
            gx_w, gy_w = to_grid(wx, wy)
            gx_d, gy_d = to_grid(dx, dy)

            x, y = gx_w, gy_w
            steps = max(abs(gx_d - gx_w), abs(gy_d - gy_w)) or 1
            step_x = (gx_d - gx_w) / steps
            step_y = (gy_d - gy_w) / steps

            for _ in range(steps):
                x += step_x
                y += step_y
                ix, iy = int(round(x)), int(round(y))
                if 0 <= ix < width and 0 <= iy < height:
                    ch = grid[iy][ix]
                    # No sobrescribir marcadores importantes (bodegas, destinos, agentes)
                    if ch not in [" ", "-", "|", "/", "\\"]:
                        continue
                    if int(round(step_x)) == 0:
                        marker = "|"
                    elif int(round(step_y)) == 0:
                        marker = "-"
                    elif (step_x > 0 and step_y > 0) or (step_x < 0 and step_y < 0):
                        marker = "\\"
                    else:
                        marker = "/"
                    grid[iy][ix] = marker

    # Marcar bodegas
    for warehouse in initial_state.warehouses:
        gx, gy = to_grid(warehouse.location.x, warehouse.location.y)
        if 0 <= gx < width and 0 <= gy < height:
            grid[gy][gx] = "W"

    # Marcar destinos
    for deliveries in deliveries_by_agent.values():
        for delivery in deliveries:
            gx, gy = to_grid(
                delivery.package.destination.x, delivery.package.destination.y
            )
            if 0 <= gx < width and 0 <= gy < height:
                grid[gy][gx] = "*"

    # Marcar agentes en su posición final
    for agent in initial_state.agents:
        gx, gy = to_grid(agent.current_location.x, agent.current_location.y)
        if 0 <= gx < width and 0 <= gy < height:
            marker = agent.id[-1] if len(agent.id) > 1 else agent.id
            grid[gy][gx] = marker

    # Construir líneas con eje Y (0..100)
    lines: list[str] = []
    for row in reversed(range(height)):
        y_val = int(row / (height - 1) * 100)
        prefix = f"{y_val:3d}|"
        lines.append(prefix + "".join(grid[row]))

    # Eje X aproximado
    axis = "  0+" + "-" * (width // 4 - 1) + "+" + "-" * (width // 4 - 1) + "+" + "-" * (width // 4 - 1) + "+" + "-" * (width // 4 - 1) + "+"
    labels = "    0   25   50   75  100"
    lines.append(axis)
    lines.append(labels)

    # Leyenda
    lines.append("")
    lines.append("Legend:")
    lines.append("  W = Warehouse  |  * = Destination  |  1-4 = Agent (final pos)")
    lines.append("  Lines (-, |, /, \\) = Delivery routes")

    return "\n".join(lines)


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
    run_basic_simulation()
    print("\n\n" + "=" * 60 + "\n")
    run_midday_agent_simulation()


if __name__ == "__main__":  # pragma: no cover
    main()
