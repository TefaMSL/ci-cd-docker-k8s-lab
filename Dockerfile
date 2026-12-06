# syntax=docker/dockerfile:1.7
FROM python:3.15-slim AS builder
WORKDIR /build
COPY app/ /build/app/
RUN python -m py_compile /build/app/server.py

FROM python:3.15-slim AS runtime
LABEL org.opencontainers.image.title="ci-cd-docker-k8s-lab" \
      org.opencontainers.image.source="https://github.com/TefaMSL/ci-cd-docker-k8s-lab" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    LISTEN_PORT=8080

RUN groupadd --system --gid 10001 appuser \
 && useradd --system --uid 10001 --gid appuser --no-create-home --shell /usr/sbin/nologin appuser

COPY --from=builder --chown=appuser:appuser /build/app /opt/app

USER appuser:appuser
WORKDIR /opt/app
EXPOSE 8080/tcp

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2)" || exit 1

ENTRYPOINT ["python", "/opt/app/server.py"]
