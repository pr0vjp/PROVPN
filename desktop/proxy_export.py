"""Bộ lọc và xuất danh sách proxy (pure Python — dễ kiểm thử và tái sử dụng)."""

from __future__ import annotations

from typing import Iterable, Sequence


def filter_proxies(
    proxies: Iterable,
    *,
    query: str = "",
    status: str = "all",
    provider: str = "all",
) -> list:
    """Lọc proxy theo từ khóa tìm kiếm, trạng thái và nhà cung cấp VPN."""
    q = (query or "").strip().lower()
    st_filter = (status or "all").strip().lower()
    prov_filter = (provider or "all").strip().lower()

    out = []
    for p in proxies:
        p_status = getattr(p, "status", None)
        p_status_val = (
            p_status.value if hasattr(p_status, "value") else str(p_status or "")
        ).lower()
        if st_filter != "all" and p_status_val != st_filter:
            continue

        p_prov = (getattr(p, "vpn_provider", None) or "").lower()
        if prov_filter != "all" and p_prov != prov_filter:
            continue

        if q:
            haystack = " ".join(
                str(x or "")
                for x in (
                    getattr(p, "port", ""),
                    getattr(p, "http_port", ""),
                    getattr(p, "name", ""),
                    getattr(p, "vpn_provider", ""),
                    getattr(p, "vpn_provider_label", ""),
                    getattr(p, "config_country", ""),
                    getattr(p, "config_country_code", ""),
                    getattr(p, "country", ""),
                    getattr(p, "factory_label", ""),
                    getattr(p, "public_ip", ""),
                    getattr(p, "local_address", ""),
                    getattr(p, "lan_address", ""),
                    p_status_val,
                )
            ).lower()
            if q not in haystack:
                continue

        out.append(p)
    return out


def _host_for_proxy(proxy) -> str:
    allow_lan = bool(getattr(proxy, "allow_lan", False))
    if allow_lan:
        lan_addr = getattr(proxy, "lan_address", "") or ""
        if ":" in lan_addr:
            return lan_addr.rsplit(":", 1)[0]
    return "127.0.0.1"


def format_proxy_line(
    proxy,
    *,
    protocol: str = "socks5",
    fmt: str = "gpm",
) -> str:
    """Định dạng 1 dòng proxy theo giao thức (socks5/http) và kiểu (gpm/url/plain)."""
    proto = (protocol or "socks5").strip().lower()
    style = (fmt or "gpm").strip().lower()

    host = _host_for_proxy(proxy)
    user = getattr(proxy, "proxy_username", "") or ""
    pwd = getattr(proxy, "proxy_password", "") or ""
    port = (
        getattr(proxy, "http_port", None)
        if proto == "http"
        else getattr(proxy, "port", None)
    )
    if port is None:
        base_port = int(getattr(proxy, "port", 30001))
        port = base_port + 10000 if proto == "http" else base_port

    if style == "url":
        scheme = "http" if proto == "http" else "socks5"
        auth = f"{user}:{pwd}@" if (user or pwd) else ""
        return f"{scheme}://{auth}{host}:{port}"

    if style == "plain":
        return f"{host}:{port}:{user}:{pwd}" if (user or pwd) else f"{host}:{port}"

    # Default: GPM / Antidetect format
    if proto == "http":
        return getattr(proxy, "gpm_http_proxy_url", None) or (
            f"{host}:{port}:{user}:{pwd}" if (user or pwd) else f"{host}:{port}"
        )
    return getattr(proxy, "gpm_proxy_url", None) or (
        f"socks5://{host}:{port}:{user}:{pwd}"
        if (user or pwd)
        else f"socks5://{host}:{port}"
    )


def export_proxies_text(
    proxies: Sequence,
    *,
    protocol: str = "socks5",
    fmt: str = "gpm",
) -> str:
    """Xuất danh sách proxy thành chuỗi nhiều dòng sạch."""
    return "\n".join(
        format_proxy_line(p, protocol=protocol, fmt=fmt) for p in proxies
    )
