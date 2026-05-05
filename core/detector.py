import re
import json
import subprocess
import psutil
from pathlib import Path
from typing import Dict, List, Optional

class SystemDetector:
    def __init__(self):
        self.os_info = self._get_os_info()
        self.ubuntu_version = self.os_info.get("VERSION_ID", "")
        self.arch = subprocess.getoutput("uname -m")
        self.ram_gb = round(psutil.virtual_memory().total / (1024**3), 2)
        self.swap_gb = round(psutil.swap_memory().total / (1024**3), 2)

    def _get_os_info(self) -> Dict:
        info = {}
        try:
            with open("/etc/os-release") as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        info[k] = v.strip('"')
        except FileNotFoundError:
            pass
        return info

    def detect_postgresql(self) -> Dict:
        try:
            version_output = subprocess.getoutput("psql --version")
            if "psql" in version_output.lower():
                version = version_output.split()[2].split(".")[0]
                port_output = subprocess.getoutput(
                    "grep -r port /etc/postgresql/*/main/postgresql.conf 2>/dev/null | awk '{print $3}'"
                )
                return {
                    "installed": True,
                    "version": version,
                    "port": port_output.strip() if port_output else "5432"
                }
        except Exception:
            pass
        return {"installed": False}

    def detect_odoo(self) -> List[Dict]:
        installs = []
        search_paths = [Path.home() / "odoo", Path("/opt/odoo"), Path("/usr/lib/odoo")]
        for base_path in search_paths:
            if not base_path.exists():
                continue
            for sub in base_path.iterdir():
                if sub.is_dir() and (sub / "odoo-bin").exists():
                    installs.append({
                        "path": str(sub),
                        "version": self._get_odoo_ver(sub)
                    })
        return installs

    def _get_odoo_ver(self, path: Path) -> Optional[str]:
        rel_file = path / "odoo" / "release.py"
        if not rel_file.exists():
            rel_file = path / "release.py"
        if rel_file.exists():
            try:
                with open(rel_file) as f:
                    content = f.read()
                    m = re.search(r'version_info\s*=\s*\((\d+),\s*(\d+)', content)
                    return f"{m.group(1)}.{m.group(2)}" if m else None
            except Exception:
                pass
        return None

    def detect_open_ports(self) -> List[int]:
        try:
            return sorted(c.laddr.port for c in psutil.net_connections(kind="tcp") if c.status == "LISTEN")
        except Exception:
            return []

    def detect_python_versions(self) -> List[str]:
        versions = set()
        try:
            python_bins = subprocess.getoutput("ls /usr/bin/python3* 2>/dev/null").splitlines()
            for bin_path in python_bins:
                if "python3" in bin_path and Path(bin_path).exists():
                    try:
                        ver = subprocess.getoutput(f"{bin_path} --version 2>&1").split()[1]
                        versions.add(ver)
                    except Exception:
                        pass
        except Exception:
            pass
        return list(versions)

    def detect_nodejs(self) -> Optional[str]:
        try:
            return subprocess.getoutput("node --version").lstrip("v")
        except Exception:
            return None

    def get_all_info(self) -> Dict:
        return {
            "os": self.os_info,
            "ubuntu_version": self.ubuntu_version,
            "arch": self.arch,
            "ram_gb": self.ram_gb,
            "swap_gb": self.swap_gb,
            "postgresql": self.detect_postgresql(),
            "odoo_installs": self.detect_odoo(),
            "open_ports": self.detect_open_ports(),
            "python_versions": self.detect_python_versions(),
            "nodejs_version": self.detect_nodejs()
        }
