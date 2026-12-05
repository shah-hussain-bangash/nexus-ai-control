# Experimental candidate only; the root Dockerfile remains unchanged.
FROM node:22-alpine@sha256:1314fb30ec37592d5845e5a160d522c0e680972aa534549940b8d73bde88481a AS ui
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM ubuntu@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd AS runtime-base
RUN apt-get update && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends ca-certificates python3 libstdc++6 libsqlite3-0 \
    && rm -rf /var/lib/apt/lists/*
# NEXUS starts Uvicorn directly; this base-image daemon is not part of its runtime.
# Remove the executable from the final filesystem, without claiming its Go code is patched.
RUN rm -f /usr/bin/pebble && test ! -e /usr/bin/pebble
RUN useradd --create-home --uid 10001 nexus

FROM runtime-base AS dependencies
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/nexus-venv
ENV PATH=/opt/nexus-venv/bin:$PATH
COPY infra/candidates/build-tools.txt /tmp/build-tools.txt
RUN python -m pip --isolated --disable-pip-version-check install \
    --index-url https://pypi.org/simple --only-binary=:all: --no-cache-dir \
    --require-hashes --upgrade -r /tmp/build-tools.txt
COPY backend/requirements.txt /tmp/requirements.txt
RUN python -m pip --isolated --disable-pip-version-check install \
    --index-url https://pypi.org/simple --only-binary=:all: --no-cache-dir \
    -r /tmp/requirements.txt

FROM dependencies AS runtime-dependencies
# Remove the installer before copying this environment into final image layers.
RUN python -m pip --disable-pip-version-check uninstall -y pip \
    && python -c "import importlib.util; assert importlib.util.find_spec('pip') is None"

FROM runtime-base AS runtime
ARG NEXUS_SOURCE_REVISION
LABEL org.opencontainers.image.revision="${NEXUS_SOURCE_REVISION}" \
      io.nexus.runtime-candidate="ubuntu2604-assessment"
ENV PATH=/opt/nexus-venv/bin:$PATH
WORKDIR /app/backend
COPY --from=runtime-dependencies /opt/nexus-venv /opt/nexus-venv
COPY backend/requirements.txt ./
COPY --chown=nexus:nexus backend/nexus ./nexus
COPY --from=ui --chown=nexus:nexus /build/dist /app/frontend/dist
RUN mkdir -p /app/backend/data && chown nexus:nexus /app/backend/data
USER nexus
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "nexus.main:app", "--host", "0.0.0.0", "--port", "8000"]
