"""Unit tests cho các thành phần lõi của PROVPN (chạy bằng unittest chuẩn)."""

from __future__ import annotations

import os
import py_compile
import sys
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

from desktop.proxy_export import export_proxies_text, filter_proxies, format_proxy_line


class TestSyntaxAndBranding(unittest.TestCase):
    def test_all_python_files_compile_cleanly(self):
        py_files = [
            p
            for p in ROOT.rglob("*.py")
            if ".venv" not in p.parts and "__pycache__" not in p.parts
        ]
        self.assertGreater(len(py_files), 20)
        for path in py_files:
            py_compile.compile(str(path), doraise=True)

    def test_no_legacy_c2v_branding_remaining(self):
        checked = 0
        for ext in ("*.py", "*.bat", "*.md", "*.sh", "Dockerfile", ".env.example"):
            for path in ROOT.rglob(ext):
                if ".venv" in path.parts or "__pycache__" in path.parts or "tests" in path.parts:
                    continue
                checked += 1
                text = path.read_text(encoding="utf-8", errors="ignore")
                self.assertNotIn("C2V Proxy", text, f"Legacy brand found in {path}")
                self.assertNotIn("C2VProxy", text, f"Legacy exe/UA found in {path}")
                self.assertNotIn("vpp.managed", text, f"Legacy label found in {path}")
        self.assertGreater(checked, 20)

    def test_requirements_has_no_unused_google_deps(self):
        req = (ROOT / "backend" / "requirements.txt").read_text(encoding="utf-8")
        self.assertNotIn("gspread", req)
        self.assertNotIn("google-auth", req)

    def test_no_large_tar_binary_committed_in_bundle(self):
        tars = list((ROOT / "bundle").glob("*.tar"))
        self.assertEqual(tars, [])


class TestEntrypointKillSwitch(unittest.TestCase):
    def test_entrypoint_has_kill_switch_and_openvpn_watchdog(self):
        script = (ROOT / "docker" / "vpn-proxy" / "entrypoint.sh").read_text(
            encoding="utf-8"
        )
        self.assertIn('KILL_SWITCH="${KILL_SWITCH:-1}"', script)
        self.assertIn("iptables -A OUTPUT -o \"$TUN_IF\" -j ACCEPT", script)
        self.assertIn("iptables -A OUTPUT -j REJECT", script)
        self.assertIn('kill -0 "$OVPN_PID"', script)
        self.assertIn('ip link show "$TUN_IF"', script)
        self.assertNotIn("cut -d. -f1-3).1", script)


class TestSettingsStore(unittest.TestCase):
    def test_save_and_apply_preserves_api_key_kill_switch_and_docker_image(self):
        import app.settings_store as store

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with patch.object(store, "get_project_root", return_value=root):
                store.save_env_settings(
                    vpn_username="nord_u",
                    vpn_password="nord_p",
                    allow_lan=False,
                    kill_switch=True,
                    api_key="secret-api-123",
                    docker_image="provpn-proxy:latest",
                )
                # Saving another provider must NOT wipe API_KEY or KILL_SWITCH
                store.save_env_settings(
                    surfshark_vpn_username="surf_u",
                    surfshark_vpn_password="surf_p",
                )
                env_data = store.load_env_file()
                self.assertEqual(env_data["VPN_USERNAME"], "nord_u")
                self.assertEqual(env_data["SURFSHARK_VPN_USERNAME"], "surf_u")
                self.assertEqual(env_data["API_KEY"], "secret-api-123")
                self.assertEqual(env_data["KILL_SWITCH"], "true")
                self.assertEqual(env_data["ALLOW_LAN"], "false")
                self.assertEqual(env_data["DOCKER_IMAGE"], "provpn-proxy:latest")

                dummy = SimpleNamespace(
                    vpn_username="",
                    vpn_password="",
                    surfshark_vpn_username="",
                    surfshark_vpn_password="",
                    pia_vpn_username="",
                    pia_vpn_password="",
                    express_vpn_username="",
                    express_vpn_password="",
                    default_proxy_user="proxyuser",
                    default_proxy_pass="proxypass",
                    allow_lan=True,
                    kill_switch=False,
                    base_port=30001,
                    docker_image="old:v1",
                    api_key="",
                )
                store.apply_env_to_settings(dummy)
                self.assertEqual(dummy.vpn_username, "nord_u")
                self.assertEqual(dummy.api_key, "secret-api-123")
                self.assertFalse(dummy.allow_lan)
                self.assertTrue(dummy.kill_switch)
                self.assertEqual(dummy.docker_image, "provpn-proxy:latest")


class TestOvpnCatalog(unittest.TestCase):
    def test_provider_root_accepts_both_direct_folder_and_ovpn_udp_subfolder(self):
        import app.ovpn_catalog as cat

        # Stub app.config / vpn_credentials if needed — ovpn_catalog only needs vpn_credentials
        cat.clear_catalog_cache()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # Case 1: files directly in nordvpn_ovpn/ (previously broken!)
            direct_dir = root / "nordvpn_ovpn"
            direct_dir.mkdir(parents=True)
            (direct_dir / "us1001.nordvpn.com.udp.ovpn").write_text(
                "client\n", encoding="utf-8"
            )
            with patch.object(cat, "get_project_root", return_value=root):
                self.assertEqual(cat.provider_root("nord"), direct_dir)
                servers = cat.list_servers("nord")
                self.assertEqual(len(servers), 1)
                self.assertEqual(servers[0].country_code, "us")
                self.assertEqual(servers[0].factory_id, "us1001")

            # Case 2: files inside pia_ovpn/ovpn_udp/
            sub_dir = root / "pia_ovpn" / "ovpn_udp"
            sub_dir.mkdir(parents=True)
            (sub_dir / "jp_tokyo.ovpn").write_text("client\n", encoding="utf-8")
            with patch.object(cat, "get_project_root", return_value=root):
                self.assertEqual(cat.provider_root("pia"), sub_dir)
                servers = cat.list_servers("pia")
                self.assertEqual(len(servers), 1)
                self.assertEqual(servers[0].country_code, "jp")


class TestProxyExportAndFilter(unittest.TestCase):
    def setUp(self):
        self.proxies = [
            SimpleNamespace(
                id=1,
                name="NordVPN · Japan · JP100",
                port=30001,
                http_port=40001,
                vpn_provider="nord",
                vpn_provider_label="NordVPN",
                config_country="Japan",
                config_country_code="jp",
                country="Japan",
                factory_label="JP100",
                public_ip="45.10.20.30",
                status=SimpleNamespace(value="running"),
                allow_lan=False,
                local_address="127.0.0.1:30001",
                lan_address="192.168.1.50:30001",
                proxy_username="u1",
                proxy_password="p1",
                gpm_proxy_url="socks5://127.0.0.1:30001:u1:p1",
                gpm_http_proxy_url="127.0.0.1:40001:u1:p1",
            ),
            SimpleNamespace(
                id=2,
                name="Surfshark · United States · US-NYC",
                port=30002,
                http_port=40002,
                vpn_provider="surfshark",
                vpn_provider_label="Surfshark",
                config_country="United States",
                config_country_code="us",
                country="United States",
                factory_label="US-NYC",
                public_ip="89.11.22.33",
                status=SimpleNamespace(value="stopped"),
                allow_lan=True,
                local_address="127.0.0.1:30002",
                lan_address="192.168.1.50:30002",
                proxy_username="u2",
                proxy_password="p2",
                gpm_proxy_url="socks5://192.168.1.50:30002:u2:p2",
                gpm_http_proxy_url="192.168.1.50:40002:u2:p2",
            ),
        ]

    def test_filter_by_query_status_provider(self):
        self.assertEqual(len(filter_proxies(self.proxies)), 2)
        self.assertEqual(
            [p.id for p in filter_proxies(self.proxies, status="running")], [1]
        )
        self.assertEqual(
            [p.id for p in filter_proxies(self.proxies, provider="surfshark")], [2]
        )
        self.assertEqual(
            [p.id for p in filter_proxies(self.proxies, query="45.10.20.30")], [1]
        )
        self.assertEqual(
            [p.id for p in filter_proxies(self.proxies, query="nyc")], [2]
        )

    def test_format_and_export_all_modes(self):
        p1, p2 = self.proxies
        self.assertEqual(
            format_proxy_line(p1, protocol="socks5", fmt="gpm"),
            "socks5://127.0.0.1:30001:u1:p1",
        )
        self.assertEqual(
            format_proxy_line(p1, protocol="http", fmt="gpm"),
            "127.0.0.1:40001:u1:p1",
        )
        self.assertEqual(
            format_proxy_line(p1, protocol="socks5", fmt="url"),
            "socks5://u1:p1@127.0.0.1:30001",
        )
        self.assertEqual(
            format_proxy_line(p2, protocol="http", fmt="url"),
            "http://u2:p2@192.168.1.50:40002",
        )
        self.assertEqual(
            format_proxy_line(p2, protocol="socks5", fmt="plain"),
            "192.168.1.50:30002:u2:p2",
        )
        exported = export_proxies_text(self.proxies, protocol="socks5", fmt="url")
        self.assertEqual(
            exported.splitlines(),
            [
                "socks5://u1:p1@127.0.0.1:30001",
                "socks5://u2:p2@192.168.1.50:30002",
            ],
        )


class TestDockerManagerSecurity(unittest.TestCase):
    def test_port_binding_and_kill_switch_in_docker_manager(self):
        src = (ROOT / "backend" / "app" / "docker_manager.py").read_text(
            encoding="utf-8"
        )
        self.assertIn('host_bind_ip = "0.0.0.0" if proxy.allow_lan else "127.0.0.1"', src)
        self.assertIn('"1080/tcp": (host_bind_ip, proxy.port)', src)
        self.assertIn('"3128/tcp": (host_bind_ip, http_port)', src)
        self.assertIn('"KILL_SWITCH": "1" if settings.kill_switch else "0"', src)
        self.assertIn('"provpn.managed": "true"', src)


if __name__ == "__main__":
    unittest.main()
