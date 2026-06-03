# Relay image for the in-tree otel-a2a-relay core chart (core/chart/).
#
# Unlike the old deploy-repo Dockerfile (which pulled core as a pinned git
# dependency), this one builds the otel-a2a-relay-core package straight from
# the surrounding in-tree source. The image, the package, and the chart all
# version together from a single commit - no git fetch, no version skew.
#
# Build context is this directory (core/):
#   docker build -f core/Dockerfile -t <ref> core
# core has no internal workspace deps, so it installs standalone.
FROM python:3.13-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /src
# Just what the build needs: the package metadata (README is the project readme),
# and the source tree. hatchling builds the wheel from src/otel_a2a_relay_core.
COPY pyproject.toml README.md ./
COPY src ./src
RUN uv venv /app/.venv \
 && VIRTUAL_ENV=/app/.venv uv pip install .

# Runtime stage: no uv, no build tooling - just the built venv.
FROM python:3.13-slim
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH"
# Bind to all interfaces inside the pod; the Service fronts it.
ENV OTEL_A2A_RELAY_HOST=0.0.0.0
ENV OTEL_A2A_RELAY_PORT=8080
EXPOSE 8080

# Installed console script from otel-a2a-relay-core.
CMD ["/app/.venv/bin/o2r-relay"]
