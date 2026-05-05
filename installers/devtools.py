from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from core.config import OdooConfig
from pathlib import Path
import json

class DevToolsInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
        self.install_dir = Path.home() / f"odoo{config.version}"
    
    def install(self):
        if self.config.install_type != "developer":
            return
        log.info("Installing development tools...")
        try:
            self._install_nodejs()
            self._install_npm_packages()
            self._install_system_tools()
            self._generate_ide_configs()
            self._setup_workspace()
            log.info("Development tools installed successfully")
        except Exception as e:
            log.error(f"Development tools installation failed: {e}")
            raise
    
    def _install_nodejs(self):
        Executor.run("apt-get install -y -qq nodejs npm", sudo=True)
        self.rollback.track_package("nodejs")
        self.rollback.track_package("npm")
    
    def _install_npm_packages(self):
        npm_packages = ["less", "rtlcss"]
        Executor.run(f"npm install -g {' '.join(npm_packages)}", sudo=True, check=False)
    
    def _install_system_tools(self):
        packages = ["git", "build-essential", "python3-dev", "libxml2-dev", "libxslt1-dev"]
        Executor.run(f"apt-get install -y -qq {' '.join(packages)}", sudo=True)
        for pkg in packages:
            self.rollback.track_package(pkg)
    
    def _generate_ide_configs(self):
        self._generate_vscode_config()
        self._generate_pycharm_config()
    
    def _generate_vscode_config(self):
        vscode_dir = self.install_dir / ".vscode"
        vscode_dir.mkdir(exist_ok=True)
        
        settings = {
            "python.venvPath": str(self.install_dir / "venv"),
            "python.linting.enabled": True,
            "python.linting.pylintEnabled": True,
            "python.formatting.provider": "black",
            "files.exclude": {
                "**/.git": True,
                "**/__pycache__": True,
                "**/*.pyc": True
            }
        }
        (vscode_dir / "settings.json").write_text(json.dumps(settings, indent=2))
        
        launch = {
            "version": "0.2.0",
            "configurations": [
                {
                    "name": "Odoo Debug",
                    "type": "python",
                    "request": "launch",
                    "program": str(self.install_dir / "odoo-bin"),
                    "args": ["-c", str(self.install_dir / "odoo.conf")],
                    "justMyCode": False
                }
            ]
        }
        (vscode_dir / "launch.json").write_text(json.dumps(launch, indent=2))
        self.rollback.track_file(str(vscode_dir))
    
    def _generate_pycharm_config(self):
        idea_dir = self.install_dir / ".idea"
        idea_dir.mkdir(exist_ok=True)
        
        workspace_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<project version="4">
  <component name="ProjectRootManager" version="2" project-jdk-name="Python {self._get_python_version()}" project-jdk-type="Python SDK" />
</project>"""
        (idea_dir / "workspace.xml").write_text(workspace_xml)
        self.rollback.track_file(str(idea_dir))
    
    def _get_python_version(self):
        try:
            return Executor.run("python3 --version", capture=True).stdout.strip().split()[1]
        except:
            return "3.11"
    
    def _setup_workspace(self):
        workspace = Path.home() / "odoo"
        dirs = ["custom-addons", "logs", "backups", "venvs"]
        for d in dirs:
            (workspace / d).mkdir(parents=True, exist_ok=True)
