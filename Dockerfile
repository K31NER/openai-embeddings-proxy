# stage 1: Definimos el constructor
FROM python:3.11-slim AS builder

WORKDIR /app

# Evitamos basura innecesaria y configuramos pip para usar el índice de CPU si no se requiere GPU
ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

COPY requirements.txt .

# Instalamos dependencias. 
# Forzamos CPU torch instalándolo en el prefijo correcto para que pase a la siguiente etapa.
RUN pip install --prefix=/install torch --index-url https://download.pytorch.org/whl/cpu \
    && pip install --prefix=/install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu

# Stage 2: Corremos la aplicacion
FROM python:3.11-slim

WORKDIR /app

# Copiamos las dependencias instaladas
COPY --from=builder /install /usr/local 

# Copiamos el código
COPY . .

# Limpieza de archivos temporales
RUN find . -type d -name "__pycache__" -exec rm -rf {} +

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]