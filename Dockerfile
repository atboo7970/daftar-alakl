# syntax=docker/dockerfile:1
# One container for all four services plus the gateway.
# The runtime is the midad 0.7.0 release binary, vendored in vendor/ as the exact bytes
# from the release archive (the upstream assets are gone), split into base64 chunks
# because a single large file could not be uploaded. Verified against the binary's own
# sha256 at build time. MIT, see vendor/LICENSE-midad.
FROM debian:bookworm-slim

ARG MIDAD_VERSION=0.7.0
ARG MIDAD_SHA256=85fef74f068c258c387d7b381f0a395a915051462d09b8f4c993d1dc2f5ccfcc

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl socat libsqlite3-0 xz-utils \
 && rm -rf /var/lib/apt/lists/*

COPY vendor/midad.b64.* /tmp/b64/
RUN set -eux; \
    cat /tmp/b64/midad.b64.* | base64 -d | xz -dc > /usr/local/bin/midad; \
    echo "${MIDAD_SHA256}  /usr/local/bin/midad" | sha256sum -c -; \
    chmod 0755 /usr/local/bin/midad; \
    rm -rf /tmp/b64; \
    test "$(midad --version)" = "midad ${MIDAD_VERSION}"

WORKDIR /app
COPY . /app
RUN chmod +x /app/docker-entrypoint.sh && mkdir -p /app/services/diary/data

ENV PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD curl -fsS "http://127.0.0.1:${PORT}/health" || exit 1

ENTRYPOINT ["/app/docker-entrypoint.sh"]
