FROM --platform=$BUILDPLATFORM alpine:3.25 AS download
ARG PB_VERSION
ARG TARGETARCH
WORKDIR /tmp
RUN set -eu; \
    echo "$PB_VERSION" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; \
    case "$TARGETARCH" in amd64|arm64) ;; *) exit 1 ;; esac; \
    url="https://ganigeorgiev.com/meta/pocketbase/pocketbase/download/v${PB_VERSION}"; \
    file="pocketbase_${PB_VERSION}_linux_${TARGETARCH}.zip"; \
    for asset in checksums.txt "$file"; do \
        for attempt in 1 2 3; do \
            wget -T 60 -O "$asset" "$url/$asset" && break; \
            [ "$attempt" -lt 3 ] || exit 1; sleep 5; \
        done; \
    done; \
    awk -v name="$file" '$2 == name { print $1 "  " name; n++ } END { exit n != 1 }' checksums.txt > expected; \
    sha256sum -c expected; \
    unzip "$file" pocketbase LICENSE.md; \
    chmod 755 pocketbase; \
    mkdir -p /runtime/pb_data

FROM alpine:3.25
ARG PB_VERSION
LABEL org.opencontainers.image.title="PocketBase" \
      org.opencontainers.image.version="${PB_VERSION}" \
      org.opencontainers.image.url="https://pocketbase.io/"
WORKDIR /pb
COPY --from=download /tmp/pocketbase /tmp/LICENSE.md ./
COPY --from=download --chown=10001:10001 /runtime/ /pb/
USER 10001:10001
EXPOSE 8090
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1:8090/api/health || exit 1
ENTRYPOINT ["/pb/pocketbase"]
CMD ["serve", "--http=0.0.0.0:8090"]
