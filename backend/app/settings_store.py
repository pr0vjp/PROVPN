from pathlib import Path

from app.paths import get_project_root

_ENV_KEYS = {
    "vpn_username": "VPN_USERNAME",
    "vpn_password": "VPN_PASSWORD",
    "surfshark_vpn_username": "SURFSHARK_VPN_USERNAME",
    "surfshark_vpn_password": "SURFSHARK_VPN_PASSWORD",
    "pia_vpn_username": "PIA_VPN_USERNAME",
    "pia_vpn_password": "PIA_VPN_PASSWORD",
    "express_vpn_username": "EXPRESS_VPN_USERNAME",
    "express_vpn_password": "EXPRESS_VPN_PASSWORD",
    "default_proxy_user": "DEFAULT_PROXY_USER",
    "default_proxy_pass": "DEFAULT_PROXY_PASS",
    "allow_lan": "ALLOW_LAN",
    "kill_switch": "KILL_SWITCH",
    "base_port": "BASE_PORT",
    "docker_image": "DOCKER_IMAGE",
    "api_key": "API_KEY",
}


def _env_path() -> Path:
    return get_project_root() / ".env"


def load_env_file() -> dict[str, str]:
    path = _env_path()
    if not path.exists():
        return {}
    data: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        data[key.strip()] = val.strip()
    return data


def apply_env_to_settings(settings_obj) -> None:
    """Load .env values into the in-memory settings object (desktop startup)."""
    env = load_env_file()
    mapping = {
        "VPN_USERNAME": "vpn_username",
        "VPN_PASSWORD": "vpn_password",
        "SURFSHARK_VPN_USERNAME": "surfshark_vpn_username",
        "SURFSHARK_VPN_PASSWORD": "surfshark_vpn_password",
        "PIA_VPN_USERNAME": "pia_vpn_username",
        "PIA_VPN_PASSWORD": "pia_vpn_password",
        "EXPRESS_VPN_USERNAME": "express_vpn_username",
        "EXPRESS_VPN_PASSWORD": "express_vpn_password",
        "DEFAULT_PROXY_USER": "default_proxy_user",
        "DEFAULT_PROXY_PASS": "default_proxy_pass",
        "DOCKER_IMAGE": "docker_image",
        "API_KEY": "api_key",
    }
    for env_key, attr in mapping.items():
        if env_key in env and env[env_key] != "":
            setattr(settings_obj, attr, env[env_key])
    if env.get("ALLOW_LAN"):
        settings_obj.allow_lan = env["ALLOW_LAN"].lower() in ("true", "1", "yes")
    if env.get("KILL_SWITCH"):
        settings_obj.kill_switch = env["KILL_SWITCH"].lower() in ("true", "1", "yes")
    if env.get("BASE_PORT"):
        try:
            settings_obj.base_port = int(env["BASE_PORT"])
        except ValueError:
            pass


def mask_saved_value(value: str, visible: int = 4) -> str:
    if not value:
        return ""
    if len(value) <= visible * 2:
        return "●" * len(value)
    return f"{value[:visible]}...{value[-visible:]}"


def save_env_settings(**kwargs) -> None:
    """Persist settings to .env while preserving API_KEY, KILL_SWITCH, DOCKER_IMAGE, etc."""
    path = _env_path()
    data = load_env_file()

    for field, env_key in _ENV_KEYS.items():
        if field not in kwargs or kwargs[field] is None:
            continue
        val = kwargs[field]
        if isinstance(val, bool):
            data[env_key] = "true" if val else "false"
        else:
            data[env_key] = str(val)

    known_keys = set(_ENV_KEYS.values())
    extra_lines = [
        f"{k}={v}" for k, v in data.items() if k not in known_keys
    ]

    lines = [
        "# NordVPN service credentials",
        f"VPN_USERNAME={data.get('VPN_USERNAME', '')}",
        f"VPN_PASSWORD={data.get('VPN_PASSWORD', '')}",
        "",
        "# Surfshark manual setup credentials",
        f"SURFSHARK_VPN_USERNAME={data.get('SURFSHARK_VPN_USERNAME', '')}",
        f"SURFSHARK_VPN_PASSWORD={data.get('SURFSHARK_VPN_PASSWORD', '')}",
        "",
        "# PIA manual OpenVPN credentials",
        f"PIA_VPN_USERNAME={data.get('PIA_VPN_USERNAME', '')}",
        f"PIA_VPN_PASSWORD={data.get('PIA_VPN_PASSWORD', '')}",
        "",
        "# ExpressVPN manual OpenVPN credentials",
        f"EXPRESS_VPN_USERNAME={data.get('EXPRESS_VPN_USERNAME', '')}",
        f"EXPRESS_VPN_PASSWORD={data.get('EXPRESS_VPN_PASSWORD', '')}",
        "",
        "# Default proxy authentication",
        f"DEFAULT_PROXY_USER={data.get('DEFAULT_PROXY_USER', 'proxyuser')}",
        f"DEFAULT_PROXY_PASS={data.get('DEFAULT_PROXY_PASS', 'proxypass')}",
        "",
        "# Security & Runtime",
        f"ALLOW_LAN={data.get('ALLOW_LAN', 'false')}",
        f"KILL_SWITCH={data.get('KILL_SWITCH', 'true')}",
        f"BASE_PORT={data.get('BASE_PORT', '30001')}",
        f"DOCKER_IMAGE={data.get('DOCKER_IMAGE', 'provpn-proxy:latest')}",
        f"API_KEY={data.get('API_KEY', '')}",
    ]
    if extra_lines:
        lines.append("")
        lines.append("# Custom")
        lines.extend(extra_lines)

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
