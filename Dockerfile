# Imagen base ligera con Python 3.11
FROM python:3.11-slim

WORKDIR /app

# Copiamos definición de proyecto primero para aprovechar cache
COPY pyproject.toml README.md ./

# Instalamos uv
RUN pip install --no-cache-dir uv

# Copiamos el código
COPY src ./src

# Instalamos dependencias del proyecto en modo editable
RUN uv pip install --system -e .

CMD ["fastbox"]
