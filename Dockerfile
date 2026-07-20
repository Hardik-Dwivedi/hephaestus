# -----------------------------------------------------------------------------
# Hephaestus Runtime Image
#
# This image hosts a single WorkspaceRuntime.
# The runtime API is exposed over HTTP and communicates with one Workspace.
#
# Persistent workspace data is expected to be mounted at:
#
#   /workspace
#
# containing:
#
#   config.json
#   state/
#   repositories/
#   outputs/
#   cache/
#   logs/
# -----------------------------------------------------------------------------

FROM python:3.12-slim

# -----------------------------------------------------------------------------
# Python settings
# -----------------------------------------------------------------------------

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/runtime

# -----------------------------------------------------------------------------
# Runtime source
# -----------------------------------------------------------------------------

WORKDIR /runtime

# -----------------------------------------------------------------------------
# Install dependencies
# -----------------------------------------------------------------------------

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# -----------------------------------------------------------------------------
# Copy runtime source
# -----------------------------------------------------------------------------

COPY . .

# -----------------------------------------------------------------------------
# Workspace layout
#
# In production this directory will usually be mounted as a Docker volume.
# -----------------------------------------------------------------------------

# Create workspace layout
RUN mkdir -p \
    /workspace/state \
    /workspace/repositories \
    /workspace/outputs \
    /workspace/cache \
    /workspace/logs

# Install example workspace
COPY example_config.json /workspace/config.json

# -----------------------------------------------------------------------------
# Networking
# -----------------------------------------------------------------------------

EXPOSE 8000

# -----------------------------------------------------------------------------
# Health Check
# -----------------------------------------------------------------------------

HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health')"

# -----------------------------------------------------------------------------
# Start Runtime API
# -----------------------------------------------------------------------------

CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]