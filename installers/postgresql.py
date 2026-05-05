from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from core.config import OdooConfig
import subprocess

class PostgreSQLInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
        self.version_map = {
            "14": "12",
            "15": "14",
            "16": "15",
            "17": "16",
            "18": "16",
            "nightly": "16"
        }
        self.target_version = self.version_map.get(config.version, "16")
    
    def install(self):
        log.info(f"Installing PostgreSQL {self.target_version}...")
        try:
            Executor.run(f"apt-get update -qq", sudo=True)
            Executor.run(f"apt-get install -y -qq postgresql-{self.target_version}", sudo=True)
            self.rollback.track_package(f"postgresql-{self.target_version}")
            
            Executor.run(f"systemctl enable postgresql", sudo=True)
            Executor.run(f"systemctl start postgresql", sudo=True)
            self.rollback.track_service("postgresql")
            
            self._configure_user()
            log.info("PostgreSQL installed successfully")
        except Exception as e:
            log.error(f"PostgreSQL installation failed: {e}")
            raise
    
    def _configure_user(self):
        log.info(f"Configuring PostgreSQL user: {self.config.db_user}")
        try:
            Executor.run(
                f"sudo -u postgres psql -c \"SELECT 1 FROM pg_user WHERE usename = '{self.config.db_user}'\"",
                check=False
            )
            create_cmd = (
                f"sudo -u postgres psql -c \"CREATE USER {self.config.db_user} "
                f"WITH PASSWORD '{self.config.db_password}' SUPERUSER CREATEDB\""
            )
            Executor.run(create_cmd, check=False)
        except Exception as e:
            log.warn(f"User configuration warning: {e}")
