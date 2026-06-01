# Base: python:3.11-slim (Debian Bookworm, glibc 2.36).
# PROHIBIDO Alpine: up-fast-downward 0.5.2 solo distribuye un wheel
# manylinux_2_28_x86_64 que exige glibc >= 2.28; musl de Alpine lo rechaza.
# No se instala Java: el wheel de up-fast-downward es binario autocontenido.

FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias primero (capa cacheada independiente del codigo).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar unicamente las carpetas de la aplicacion.
# El backend resuelve rutas con BASE = Path(__file__).resolve().parent.parent,
# que con WORKDIR /app apunta a /app (donde viven backend/ frontend/ examples/).
COPY backend/ backend/
COPY frontend/ frontend/
COPY examples/ examples/

EXPOSE 8003

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8003"]
