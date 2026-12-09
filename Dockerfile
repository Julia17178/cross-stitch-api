# Build the final application image on Python's slim runtime image.
FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Copy dependency metadata and install production dependencies.
COPY pyproject.toml ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir .

COPY app ./app

# Use a non-root account for the application process.
RUN groupadd --system app \
    && useradd --system --gid app --create-home app
USER app

# Document the port the API listens on.
EXPOSE 8000

# Start the FastAPI application with Uvicorn when the container runs.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
