# syntax=docker/dockerfile:1
# One container for all four services plus the gateway.
# The runtime is the published midad binary, pinned and checksum-verified.
FROM debian:bookworm-slim

ARG MIDAD_VERSION=0.7.0
ARG MIDAD_SHA256=a542b9dcce55b2604713cffbc2dd4f12640174aacabefa9e0a42e41771736ca8

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl socat libsqlite3-0 \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl -fsSL -o /tmp/midad.tgz "https://github.com/midadlang/midad/releases/download/v${MIDAD_VERSION}/midad-x86_64-unknown-linux-gnu.tar.gz"; \
    echo "${MIDAD_SHA256}  /tmp/midad.tgz" | sha256sum -c -; \
    tar -xzf /tmp/midad.tgz -C /usr/local/bin midad; \
    chmod 0755 /usr/local/bin/midad; \
    rm -f /tmp/midad.tgz; \
    midad --version

WORKDIR /app
COPY . /app
RUN chmod +x /app/docker-entrypoint.sh && mkdir -p /app/services/diary/data

ENV PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD curl -fsS "http://127.0.0.1:${PORT}/health" || exit 1

ENTRYPOINT ["/app/docker-entrypoint.sh"]
