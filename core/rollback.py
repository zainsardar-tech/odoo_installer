import json
from pathlib import Path
from typing import Dict, List
from core.logger import log
from core.executor import Executor

class RollbackManager:
    STATE_FILE = Path.home() / "odoo-installer" / "state" / "install_state.json"
    
    def __init__(self):
        self.STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.state = self._load_state()
    
    def _load_state(self) -> Dict:
        if self.STATE_FILE.exists():
            try:
                with open(self.STATE_FILE) as f:
                    return json.load(f)
            except Exception:
                pass
        return {"files": [], "services": [], "packages": [], "users": [], "backups": []}
    
    def save_state(self):
        with open(self.STATE_FILE, "w") as f:
            json.dump(self.state, f, indent=2)
    
    def track_file(self, path: str):
        if path not in self.state["files"]:
            self.state["files"].append(path)
            self.save_state()
    
    def track_service(self, name: str):
        if name not in self.state["services"]:
            self.state["services"].append(name)
            self.save_state()
    
    def track_package(self, pkg: str):
        if pkg not in self.state["packages"]:
            self.state["packages"].append(pkg)
            self.save_state()
    
    def track_user(self, username: str):
        if username not in self.state["users"]:
            self.state["users"].append(username)
            self.save_state()
    
    def backup_file(self, path: str):
        from pathlib import Path as P
        src = P(path)
        if src.exists():
            import time
            backup_path = str(src) + f".bak-{int(time.time())}"
            Executor.run(f"cp {path} {backup_path}", sudo=True, check=False)
            self.state["backups"].append(backup_path)
            self.save_state()
    
    def rollback(self):
        log.info("Starting rollback...")
        for f in self.state["files"]:
            try:
                if Path(f).exists():
                    Path(f).unlink()
                    log.info(f"Removed {f}")
            except Exception as e:
                log.warn(f"Failed to remove {f}: {e}")
        
        for svc in self.state["services"]:
            try:
                Executor.run(f"systemctl disable {svc}", sudo=True, check=False)
                Executor.run(f"systemctl stop {svc}", sudo=True, check=False)
            except Exception:
                pass
        
        if self.state["packages"]:
            try:
                Executor.run(f"apt-get remove -y {' '.join(self.state['packages'])}", sudo=True, check=False)
            except Exception:
                pass
        
        for backup in self.state["backups"]:
            try:
                if Path(backup).exists():
                    original = backup.rsplit(".bak-", 1)[0]
                    Executor.run(f"mv {backup} {original}", sudo=True, check=False)
            except Exception:
                pass
        
        self.state = {"files": [], "services": [], "packages": [], "users": [], "backups": []}
        self.save_state()
        log.info("Rollback complete")
