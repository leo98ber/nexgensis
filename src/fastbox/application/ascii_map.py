from __future__ import annotations


def build_ascii_map(initial_state, deliveries_by_agent, width: int = 50, height: int = 25) -> str:
    """Builds an ASCII map with warehouses, destinations, agents, and routes.

    - Y axis with 0..100 marks on the left
    - X axis with 0,25,50,75,100 marks at the bottom
    - Warehouses: "W"
    - Destinations: "*"
    - Agents: last character of the id (1,2,3,4)
    - Routes: simple lines between warehouse and destination (-, |, /, \)
    """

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

    for warehouse in initial_state.warehouses:
        gx, gy = to_grid(warehouse.location.x, warehouse.location.y)
        if 0 <= gx < width and 0 <= gy < height:
            grid[gy][gx] = "W"

    for deliveries in deliveries_by_agent.values():
        for delivery in deliveries:
            gx, gy = to_grid(
                delivery.package.destination.x, delivery.package.destination.y
            )
            if 0 <= gx < width and 0 <= gy < height:
                grid[gy][gx] = "*"

    for agent in initial_state.agents:
        gx, gy = to_grid(agent.current_location.x, agent.current_location.y)
        if 0 <= gx < width and 0 <= gy < height:
            marker = agent.id[-1] if len(agent.id) > 1 else agent.id
            grid[gy][gx] = marker

    lines: list[str] = []
    for row in reversed(range(height)):
        y_val = int(row / (height - 1) * 100)
        prefix = f"{y_val:3d}|"
        lines.append(prefix + "".join(grid[row]))

    axis = "  0+" + "-" * (width // 4 - 1) + "+" + "-" * (width // 4 - 1) + "+" + "-" * (width // 4 - 1) + "+" + "-" * (width // 4 - 1) + "+"
    labels = "    0   25   50   75  100"
    lines.append(axis)
    lines.append(labels)

    lines.append("")
    lines.append("Legend:")
    lines.append("  W = Warehouse  |  * = Destination  |  1-4 = Agent (final pos)")
    lines.append("  Lines (-, |, /, \\) = Delivery routes")

    return "\n".join(lines)
