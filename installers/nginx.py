from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from jinja2 import Environment, FileSystemLoader
from core.config import OdooConfig

class NginxInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
    
    def install(self):
        if not self.config.nginx_enabled:
            return
        log.info("Installing Nginx...")
        try:
            Executor.run("apt-get install -y -qq nginx certbot python3-certbot-nginx", sudo=True)
            self.rollback.track_package("nginx")
            self.rollback.track_package("certbot")
            self.rollback.track_package("python3-certbot-nginx")
            
            self._configure_nginx()
            Executor.run("systemctl enable nginx", sudo=True)
            Executor.run("systemctl start nginx", sudo=True)
            self.rollback.track_service("nginx")
            
            if self.config.ssl_enabled and self.config.domain:
                self._configure_ssl()
            
            log.info("Nginx configured successfully")
        except Exception as e:
            log.error(f"Nginx installation failed: {e}")
            raise
    
    def _configure_nginx(self):
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("nginx.conf.j2")
        config_content = template.render(
            domain=self.config.domain or "localhost",
            port=self.config.port,
            longpolling_port=self.config.longpolling_port
        )
        nginx_config = f"/etc/nginx/sites-available/odoo{self.config.version}"
        self.rollback.backup_file(nginx_config)
        with open(nginx_config, "w") as f:
            f.write(config_content)
        Executor.run(f"ln -sf {nginx_config} /etc/nginx/sites-enabled/", sudo=True)
        Executor.run("nginx -t", sudo=True)
    
    def _configure_ssl(self):
        log.info("Configuring SSL with Certbot...")
        Executor.run(
            f"certbot --nginx -d {self.config.domain} --non-interactive --agree-tos --email admin@{self.config.domain}",
            sudo=True,
            check=False
        )
