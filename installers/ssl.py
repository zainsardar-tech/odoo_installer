from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from core.config import OdooConfig

class SSLInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
    
    def install(self):
        if not self.config.ssl_enabled or not self.config.domain:
            return
        log.info("Installing SSL certificate...")
        try:
            Executor.run("apt-get install -y -qq certbot python3-certbot-nginx", sudo=True)
            self.rollback.track_package("certbot")
            self.rollback.track_package("python3-certbot-nginx")
            
            cmd = (
                f"certbot --nginx -d {self.config.domain} "
                f"--non-interactive --agree-tos "
                f"--email admin@{self.config.domain}"
            )
            Executor.run(cmd, sudo=True, check=False)
            
            self._configure_auto_renewal()
            log.info("SSL certificate installed successfully")
        except Exception as e:
            log.error(f"SSL installation failed: {e}")
            raise
    
    def _configure_auto_renewal(self):
        cron_entry = "0 3 * * * certbot renew --quiet > /dev/null 2>&1"
        Executor.run(f'(crontab -l 2>/dev/null; echo "{cron_entry}") | crontab -', sudo=True, check=False)
