# Experimental candidate only; the root Dockerfile remains unchanged.
FROM node:22-alpine@sha256:1314fb30ec37592d5845e5a160d522c0e680972aa534549940b8d73bde88481a AS ui
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM ubuntu@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd
ARG NEXUS_SOURCE_REVISION
LABEL org.opencontainers.image.revision="${NEXUS_SOURCE_REVISION}" \
      io.nexus.runtime-candidate="ubuntu2604-assessment"
RUN apt-get update && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends ca-certificates python3 python3-venv libstdc++6 libsqlite3-0 \
    && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 10001 nexus && python3 -m venv /opt/nexus-venv
ENV PATH=/opt/nexus-venv/bin:$PATH
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=nexus:nexus backend/nexus ./nexus
COPY --from=ui --chown=nexus:nexus /build/dist /app/frontend/dist
RUN mkdir -p /app/backend/data && chown nexus:nexus /app/backend/data
USER nexus
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "nexus.main:app", "--host", "0.0.0.0", "--port", "8000"]
