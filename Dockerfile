FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    BIOSAMPLES_CORPUS=/srv/biosamples/corpus \
    BIOSAMPLES_CATALOG=/srv/biosamples/catalog/catalog.json \
    BIOSAMPLES_SKILL=/srv/biosamples/skill/biosamples \
    BIOSAMPLES_WORK=/work

WORKDIR /srv/biosamples

# Minimal runtime deps; h5py wheels include libhdf5.
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

# Copy the repository (excluding service/test dirs via .dockerignore), move the
# format folders into a read-only corpus directory, then build the catalog and
# generated skill references.
COPY . /srv/biosamples
RUN mkdir -p /srv/biosamples/corpus /srv/biosamples/catalog /work \
    && cd /srv/biosamples \
    && for d in */; do d="${d%/}"; case "$d" in src|skill|scripts|tests|catalog|corpus|docs|work) ;; *) mv "$d" corpus/ ;; esac; done \
    && biosamples build-catalog \
    && chmod -R a-w /srv/biosamples/corpus \
    && useradd --create-home --shell /usr/sbin/nologin biosamples \
    && chown -R biosamples:biosamples /work /srv/biosamples/catalog /srv/biosamples/skill

USER biosamples
WORKDIR /srv/biosamples

EXPOSE 8000
VOLUME ["/work"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3)"

ENTRYPOINT ["biosamples"]
CMD ["serve", "--host", "0.0.0.0", "--port", "8000"]
