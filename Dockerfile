FROM node:22-alpine@sha256:1314fb30ec37592d5845e5a160d522c0e680972aa534549940b8d73bde88481a AS ui
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12.16-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
# Base identity is reviewed; install current distro fixes, then inventory the result.
# Package repositories are mutable: the build receipt/SBOM identifies each output.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 10001 nexus
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=nexus:nexus backend/nexus ./nexus
COPY --from=ui --chown=nexus:nexus /build/dist /app/frontend/dist
RUN mkdir -p /app/backend/data && chown nexus:nexus /app/backend/data
USER nexus
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "nexus.main:app", "--host", "0.0.0.0", "--port", "8000"]
