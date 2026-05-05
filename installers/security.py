from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from core.config import OdooConfig

class SecurityInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
    
    def install(self):
        if self.config.install_type != "production":
            return
        log.info("Configuring security settings...")
        try:
            self._configure_firewall()
            self._configure_fail2ban()
            self._secure_postgresql()
            log.info("Security configuration completed")
        except Exception as e:
            log.error(f"Security configuration failed: {e}")
            raise
    
    def _configure_firewall(self):
        Executor.run("apt-get install -y -qq ufw", sudo=True)
        self.rollback.track_package("ufw")
        Executor.run("ufw --force enable", sudo=True)
        Executor.run(f"ufw allow {self.config.port}/tcp", sudo=True)
        Executor.run("ufw allow 22/tcp", sudo=True)
        if self.config.nginx_enabled:
            Executor.run("ufw allow 80/tcp", sudo=True)
            Executor.run("ufw allow 443/tcp", sudo=True)
        self.rollback.track_service("ufw")
    
    def _configure_fail2ban(self):
        Executor.run("apt-get install -y -qq fail2ban", sudo=True)
        self.rollback.track_package("fail2ban")
        Executor.run("systemctl enable fail2ban", sudo=True)
        Executor.run("systemctl start fail2ban", sudo=True)
        self.rollback.track_service("fail2ban")
    
    def _secure_postgresql(self):
        pg_hba = "/etc/postgresql/*/main/pg_hba.conf"
        Executor.run(
            f"sed -i 's/trust/md5/g' {pg_hba}",
            sudo=True,
            check=False
        )
        Executor.run("systemctl restart postgresql", sudo=True)
