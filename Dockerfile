# Use the same uv version you installed to manage dependencies in the image.
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

# Use Python 3.12 as the service's runtime.
FROM python:3.12-slim

# Copy uv into the Python image.
COPY --from=uv /uv /uvx /bin/

# Keep Python output visible in Docker logs and avoid unnecessary bytecode files.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy

# Set the working directory inside the container.
WORKDIR /app

# Copy dependency metadata first so Docker can cache dependency installation.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-install-project

# Copy the application source and install the project.
COPY src ./src
RUN uv sync --frozen

# Document the port the API listens on.
EXPOSE 8000

# Start FastAPI with Uvicorn inside the container.
CMD ["uv", "run", "--no-sync", "uvicorn", "dawlogs_ai_service.main:app", "--host", "0.0.0.0", "--port", "8000"]