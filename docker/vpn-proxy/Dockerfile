FROM ubuntu:22.04

LABEL org.opencontainers.image.title="PROVPN Proxy" \
      org.opencontainers.image.description="OpenVPN + microsocks (SOCKS5) + tinyproxy (HTTP) with iptables Kill-Switch" \
      org.opencontainers.image.version="2.0.0"

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    openvpn \
    microsocks \
    tinyproxy \
    curl \
    bash \
    iptables \
    iproute2 \
    dnsutils \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY entrypoint.sh /entrypoint.sh
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh

HEALTHCHECK --interval=30s --timeout=5s --start-period=45s --retries=3 \
    CMD ip link show tun0 >/dev/null 2>&1 || ip link show tap0 >/dev/null 2>&1

ENTRYPOINT ["/entrypoint.sh"]
