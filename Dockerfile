# syntax=docker/dockerfile:1
# One container for all four services plus the gateway.
# The runtime is the midad release binary, downloaded at build time from the team's
# published release asset and verified against the checksum they publish with it.
# The version, URL, checksum and size live in ONE place: midad-version.env (shared
# with scripts/get-midad.sh). Build needs network; that is the trade for not carrying
# a 17 MB binary in the repo, which made every midad upgrade a file-transport job.
# MIT, see vendor/LICENSE-midad.
FROM debian:bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl socat libsqlite3-0 xz-utils \
 && rm -rf /var/lib/apt/lists/*

COPY midad-version.env /tmp/midad-version.env
RUN set -eux; \
    . /tmp/midad-version.env; \
    curl -fsSL -o /tmp/midad.tar.gz "$MIDAD_URL"; \
    curl -fsSL -o /tmp/midad.tar.gz.sha256 "$MIDAD_URL.sha256"; \
    grep -q "$MIDAD_SHA256" /tmp/midad.tar.gz.sha256; \
    cd /tmp; \
    sed "s#$(basename "$MIDAD_URL")#midad.tar.gz#" midad.tar.gz.sha256 | sha256sum -c -; \
    test "$(wc -c < /tmp/midad.tar.gz)" = "$MIDAD_BYTES"; \
    tar xzf /tmp/midad.tar.gz -C /tmp; \
    echo "$MIDAD_BIN_SHA256  /tmp/midad" | sha256sum -c -; \
    install -m 0755 /tmp/midad /usr/local/bin/midad; \
    rm -f /tmp/midad /tmp/midad.tar.gz /tmp/midad.tar.gz.sha256 /tmp/libmidad_rt.a /tmp/midad-version.env; \
    test "$(midad --version)" = "midad ${MIDAD_VERSION}"

WORKDIR /app
COPY . /app
RUN chmod +x /app/docker-entrypoint.sh && mkdir -p /app/services/diary/data

ENV PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD curl -fsS "http://127.0.0.1:${PORT}/health" || exit 1

ENTRYPOINT ["/app/docker-entrypoint.sh"]
