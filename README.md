# FastBox Delivery Simulator

Simulador de entregas para la compañía ficticia **FastBox**, implementado con arquitectura hexagonal.

## Estructura de carpetas

- `src/fastbox/domain/`
- `src/fastbox/application/`
- `src/fastbox/application/ports/`
- `src/fastbox/application/use_cases/`
- `src/fastbox/infrastructure/`
- `src/fastbox/infrastructure/adapters/`
- `src/fastbox/config/`
- `src/fastbox/entrypoints/`

## Ejecución en local (con uv)

```bash
# Desde la raíz del proyecto
uv pip install -e .
fastbox
```

## Ejecución con Docker

```bash
# Construir
docker compose build

# Ejecutar
docker compose up
```

Más adelante se añadirá documentación detallada sobre los protocolos, factories y builders.
