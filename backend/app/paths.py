from pathlib import Path
import sys


def get_project_root() -> Path:
    """Resolve writable app root (next to PROVPN.exe when frozen, repo root in dev)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    here = Path(__file__).resolve().parent.parent
    if (here.parent / "docker").exists():
        return here.parent
    return here


def get_resource_root() -> Path:
    """Resolve read-only bundled assets root (_MEIPASS for PyInstaller --onefile)."""
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return Path(sys.executable).resolve().parent
    return get_project_root()


def get_docker_context_dir() -> Path:
    """Locate docker/vpn-proxy context (prefers local override, falls back to bundled)."""
    local_dir = get_project_root() / "docker" / "vpn-proxy"
    if (local_dir / "Dockerfile").is_file():
        return local_dir
    return get_resource_root() / "docker" / "vpn-proxy"


def get_bundle_dir() -> Path:
    """Read-only assets shipped with the app (image tar, catalogs…)."""
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            bundled = Path(meipass) / "bundle"
            if bundled.is_dir():
                return bundled
        next_to_exe = Path(sys.executable).resolve().parent / "bundle"
        if next_to_exe.is_dir():
            return next_to_exe
    root = get_project_root()
    return root / "bundle"
