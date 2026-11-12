# Build: docker build -f app/Dockerfile .   (contexto = raiz do repo; ver .dockerignore)

# --- Estágio 1: build do front (React + Vite) ---
FROM node:24-slim AS frontend
WORKDIR /build
COPY app/frontend/package.json app/frontend/package-lock.json ./
RUN npm ci
COPY app/frontend/ ./
RUN npm run build

# --- Estágio 2: runtime (FastAPI + Tesseract + Visão + IA) ---
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    FRONTEND_DIST=/app/frontend/dist \
    VISAO_PATH=/app/visao \
    TESSDATA_PREFIX=/app/visao/tessdata \
    ZONARI_IA_PATH=/app/ia

# Tesseract só com o idioma inglês/OSD do pacote; o português vem de tessdata/por.traineddata (Visão).
# hadolint ignore=DL3008
RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system --gid 10001 zonari && useradd --system --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin zonari

WORKDIR /app/backend
COPY app/backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY app/backend/ ./
COPY Entregaveis/Visão.Computacional/pipeline /app/visao/pipeline
COPY Entregaveis/Visão.Computacional/geo /app/visao/geo
COPY Entregaveis/Visão.Computacional/tessdata /app/visao/tessdata
# IA Generativa: só o pacote e a base de conhecimento (prompts vão dentro do pacote); sem tests, dados nem evidências.
COPY Entregaveis/IA.Generativa/zonari_ia /app/ia/zonari_ia
COPY Entregaveis/IA.Generativa/base_conhecimento /app/ia/base_conhecimento
COPY --from=frontend /build/dist /app/frontend/dist

USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"]

CMD ["uvicorn", "zonari_api.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips=*"]
