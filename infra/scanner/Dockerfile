FROM python:3.12-slim
RUN apt-get update && apt-get install --no-install-recommends -y clamav \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/nexus-scanner
COPY backend/nexus/scanner_entry.py /opt/nexus-scanner/entry.py
RUN rm -rf /var/lib/clamav && mkdir -p /input /work /var/lib/clamav
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 65532:65532
ENTRYPOINT ["python", "/opt/nexus-scanner/entry.py"]
