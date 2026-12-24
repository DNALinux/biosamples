FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    BIOSAMPLES_CORPUS=/srv/biosamples/corpus \
    BIOSAMPLES_CATALOG=/srv/biosamples/catalog/catalog.json \
    BIOSAMPLES_SKILL=/srv/biosamples/app/skill/biosamples \
    BIOSAMPLES_WORK=/work

WORKDIR /srv/biosamples

# Minimal runtime deps; h5py wheels include libhdf5.
COPY app/pyproject.toml ./app/pyproject.toml
COPY app/src ./app/src
RUN pip install --no-cache-dir ./app

# Corpus, app code, skill and repo metadata. Build context is the repository root.
COPY formats ./corpus
COPY app ./app
COPY README.md LICENSE CITATION.cff ./

RUN mkdir -p /srv/biosamples/catalog /work \
    && biosamples build-catalog \
    && chmod -R a-w /srv/biosamples/corpus \
    && useradd --create-home --shell /usr/sbin/nologin biosamples \
    && chown -R biosamples:biosamples /work /srv/biosamples/catalog /srv/biosamples/app/skill

USER biosamples
WORKDIR /srv/biosamples

EXPOSE 8000
VOLUME ["/work"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3)"

ENTRYPOINT ["biosamples"]
CMD ["serve", "--host", "0.0.0.0", "--port", "8000"]
