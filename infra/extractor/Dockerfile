FROM python:3.12-slim
RUN apt-get update && apt-get install --no-install-recommends -y tesseract-ocr tesseract-ocr-eng tesseract-ocr-ara \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/extractor
COPY infra/extractor/requirements.txt /opt/extractor/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
RUN mkdir -p /input /work nexus && touch nexus/__init__.py
COPY backend/nexus/extract_worker.py backend/nexus/csv_extraction.py backend/nexus/xlsx_extraction.py backend/nexus/text_extraction.py backend/nexus/docx_extraction.py backend/nexus/container_entry.py /opt/extractor/nexus/
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_THREAD_LIMIT=1
USER 65532:65532
ENTRYPOINT ["python", "-m", "nexus.container_entry"]
