# FastBox Delivery Simulator

FastBox is a small delivery day simulator for a fictional company, implemented using a **hexagonal architecture** (domain, application, infrastructure, entrypoints).

The goal of the project is to model agents, warehouses and packages, simulate delivery routes, and compute basic performance metrics (distance, efficiency, best agent), while keeping a clean separation of concerns.

---

## Project structure

- `src/fastbox/domain/`
  - Core domain model: entities, value objects and domain services.
- `src/fastbox/application/`
  - Application layer, use cases and higher-level orchestration.
- `src/fastbox/application/ports/`
  - Ports (interfaces/protocols) for repositories and use cases.
- `src/fastbox/application/use_cases/`
  - Concrete use cases, e.g. `SimulateDeliveryDayUseCase`.
- `src/fastbox/infrastructure/`
  - Infrastructure adapters and persistence (JSON repositories).
- `src/fastbox/config/`
  - Settings and dependency container wiring.
- `src/fastbox/entrypoints/`
  - CLI entrypoint and console reporting.
- `data/`
  - Example dataset with warehouses, agents and packages.
- `reports/`
  - Generated reports (JSON + CSV) after running simulations.
- `tests/`
  - Pytest-based test suite for domain, application and infrastructure.

---

## Installation and local usage

### Requirements

- Python **3.11** or newer
- `pip` (or `uv`) to install dependencies

### Install in editable mode

From the project root:

```bash
python -m pip install -e .[tests]
```

This installs the `fastbox` CLI script and the testing / linting tools (pytest, flake8, isort).

### Run the simulator from the CLI

```bash
# Basic scenario (default)
fastbox

# Explicit basic scenario
fastbox --scenario basic

# Midday agent scenario (A4 joins at midday)
fastbox --scenario midday
```

The CLI prints a detailed log of the day, metrics per agent, and an ASCII map of warehouses, destinations and routes. It also writes:

- `reports/report.json` with per-agent metrics and best agent
- `reports/best_agent.csv` with the best agent summary

---

## Running with Docker

A lightweight Docker image is provided.

Build the image and start the default service:

```bash
docker compose build

# Run the main simulator service
docker compose up fastbox
```

This will run the `fastbox` CLI inside the container, mounting local `src/`, `data/` and `reports/` directories.

---

## Testing

The project uses **pytest** and provides a test suite that covers:

- Domain value objects (`Location`, `Distance`), entities (`Agent`, `Package`, `Warehouse`) and services
- Application use case `SimulateDeliveryDayUseCase`
- ASCII map rendering in `application/ascii_map.py`
- JSON data source and repositories
- A small smoke test for the CLI

Run all tests locally:

```bash
pytest
```

Or using the Docker test service:

```bash
# Build the test image (if not already built)
docker compose build fastbox-tests

# Run the full test suite
docker compose run --rm fastbox-tests
```

---

## Linting and import order

The project uses **flake8** and **isort** to keep code style consistent.

### flake8

Configuration is stored in `.flake8` with, among others:

- `max-line-length = 120`
- A curated set of error and warning codes (E*, W*, F*)

Run flake8 locally:

```bash
flake8 src tests
```

Or inside the Docker test container:

```bash
docker compose run --rm fastbox-tests flake8 src tests
```

### isort

`isort` is used to keep imports ordered and grouped.

Check import ordering only:

```bash
isort --check-only src tests
```

Automatically apply import sorting:

```bash
isort src tests
```

---

## Continuous Integration (GitHub Actions)

The repository includes a minimal CI workflow at:

- `.github/workflows/ci.yml`

On every push or pull request to `main`, GitHub Actions will:

1. Set up Python 3.11
2. Install the project with `.[tests]`
3. Run `isort --check-only src tests`
4. Run `flake8 src tests`
5. Run the pytest test suite

This ensures that code style and tests stay green before changes are merged.

---

## Extending the simulator

The project is structured to make it easy to evolve:

- Add new domain rules in `src/fastbox/domain/`
- Introduce new use cases under `src/fastbox/application/use_cases/`
- Add new adapters (e.g. databases, APIs) under `src/fastbox/infrastructure/`
- Extend the CLI or add other entrypoints in `src/fastbox/entrypoints/`

Because the application layer depends on **ports** (`application/ports`), you can swap implementations without changing business logic.
