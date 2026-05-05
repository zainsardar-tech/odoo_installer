from pathlib import Path
import subprocess
from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from jinja2 import Environment, FileSystemLoader
from core.config import OdooConfig
import shutil

class OdooInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
        self.install_dir = Path.home() / f"odoo{config.version}"
        self.venv_dir = self.install_dir / "venv"
        self.addons_dir = Path.home() / "odoo" / "custom-addons"
    
    def install(self):
        log.info(f"Installing Odoo {self.config.version}...")
        try:
            self._create_user()
            self._clone_source()
            self._setup_venv()
            self._install_dependencies()
            self._generate_config()
            self._create_service()
            self._create_directories()
            log.info("Odoo installation completed successfully")
        except Exception as e:
            log.error(f"Odoo installation failed: {e}")
            raise
    
    def _create_user(self):
        if self.config.install_type == "production":
            try:
                Executor.run(f"id -u {self.config.user}", check=False)
                Executor.run(f"useradd -m -s /bin/bash {self.config.user}", sudo=True, check=False)
                self.rollback.track_user(self.config.user)
            except Exception:
                pass
    
    def _clone_source(self):
        self.install_dir.mkdir(parents=True, exist_ok=True)
        if self.config.version == "nightly":
            repo = "https://github.com/odoo/odoo.git"
            branch = "master"
        else:
            repo = "https://github.com/odoo/odoo.git"
            branch = f"{self.config.version}.0"
        
        if not (self.install_dir / "odoo-bin").exists():
            Executor.run(f"git clone -b {branch} --depth 1 {repo} {self.install_dir}")
            self.rollback.track_file(str(self.install_dir))
    
    def _setup_venv(self):
        if not self.venv_dir.exists():
            Executor.run(f"python3 -m venv {self.venv_dir}")
            self.rollback.track_file(str(self.venv_dir))
    
    def _install_dependencies(self):
        req_file = self.install_dir / "requirements.txt"
        if req_file.exists():
            Executor.run(f"{self.venv_dir}/bin/pip install -q --upgrade pip")
            Executor.run(f"{self.venv_dir}/bin/pip install -r {req_file}")
        
        dev_packages = ["debugpy", "black", "pylint", "flake8", "ipython"]
        if self.config.install_type == "developer":
            Executor.run(f"{self.venv_dir}/bin/pip install {' '.join(dev_packages)}")
    
    def _generate_config(self):
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("odoo.conf.j2")
        config_content = template.render(
            version=self.config.version,
            addons_path=str(self.addons_dir),
            db_user=self.config.db_user,
            db_password=self.config.db_password,
            master_password=self.config.master_password,
            port=self.config.port,
            longpolling_port=self.config.longpolling_port,
            user=self.config.user
        )
        config_path = self.install_dir / "odoo.conf"
        config_path.write_text(config_content)
        self.rollback.track_file(str(config_path))
    
    def _create_service(self):
        if self.config.install_type == "production":
            env = Environment(loader=FileSystemLoader("templates"))
            template = env.get_template("systemd.service.j2")
            service_content = template.render(
                user=self.config.user,
                install_dir=str(self.install_dir),
                venv_dir=str(self.venv_dir)
            )
            service_path = Path(f"/etc/systemd/system/odoo{self.config.version}.service")
            self.rollback.backup_file(str(service_path))
            with open(service_path, "w") as f:
                f.write(service_content)
            Executor.run("systemctl daemon-reload", sudo=True)
            Executor.run(f"systemctl enable odoo{self.config.version}", sudo=True)
            self.rollback.track_service(f"odoo{self.config.version}")
    
    def _create_directories(self):
        dirs = [
            self.install_dir / "logs",
            self.install_dir / "backups",
            self.addons_dir
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)
            if self.config.install_type == "production":
                Executor.run(f"chown -R {self.config.user}:{self.config.user} {d}", sudo=True)
