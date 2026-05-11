FROM python:3.11-slim

WORKDIR /apps

COPY requirements/ requirements/

RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    poppler-utils \
    libtesseract-dev \
    && rm -rf /var/lib/apt/lists/*

RUN  python3 -m venv .venv


RUN .venv/bin/pip install --upgrade pip
RUN .venv/bin/pip install --no-cache-dir -r requirements/dev.txt --index-url https://pypi.org/simple

copy .env .env

COPY app/ app/
COPY tests/ tests/
RUN mkdir -p storage/vector_index

# Données persistantes : index FAISS par user + registre SQLite (indexed_sources.db)
VOLUME /apps/storage

CMD [".venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]