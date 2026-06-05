# Krishi Mitra backend image — slim Python base, CPU-only (no GPU).
FROM python:3.11-slim

# Do not write .pyc files; stream logs straight to the console.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# System dependencies:
#   libpq-dev  -> needed to build/run the PostgreSQL driver
#   gdal-bin / libgdal-dev -> geospatial support used by GeoAlchemy2 + PostGIS
#   gcc / g++  -> compile native Python wheels (numpy, prophet, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpq-dev \
        gdal-bin \
        libgdal-dev \
        gcc \
        g++ \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps first so Docker can cache this layer between builds.
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy the application code.
COPY . .

EXPOSE 8000

# Start the FastAPI app with the production-grade Uvicorn server.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
