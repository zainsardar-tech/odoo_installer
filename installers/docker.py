from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from core.config import OdooConfig
from jinja2 import Environment, FileSystemLoader

class DockerInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
    
    def install(self):
        if not self.config.install_docker:
            return
        log.info("Installing Docker...")
        try:
            Executor.run("apt-get update -qq", sudo=True)
            Executor.run("apt-get install -y -qq ca-certificates curl gnupg", sudo=True)
            
            Executor.run("install -m 0755 -d /etc/apt/keyrings", sudo=True)
            Executor.run("curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg", sudo=True)
            
            os_release = Executor.run("echo $(. /etc/os-release && echo $VERSION_CODENAME)", capture=True)
            arch = Executor.run("dpkg --print-architecture", capture=True)
            
            repo_line = f"deb [arch={arch.stdout.strip()} signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu {os_release.stdout.strip()} stable"
            Executor.run(f'echo "{repo_line}" | sudo tee /etc/apt/sources.list.d/docker.list', sudo=True)
            
            Executor.run("apt-get update -qq", sudo=True)
            Executor.run("apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-compose-plugin", sudo=True)
            
            self.rollback.track_package("docker-ce")
            self.rollback.track_package("docker-ce-cli")
            self.rollback.track_package("containerd.io")
            self.rollback.track_package("docker-compose-plugin")
            
            Executor.run("systemctl enable docker", sudo=True)
            Executor.run("systemctl start docker", sudo=True)
            self.rollback.track_service("docker")
            
            self._generate_docker_compose()
            log.info("Docker installed successfully")
        except Exception as e:
            log.error(f"Docker installation failed: {e}")
            raise
    
    def _generate_docker_compose(self):
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template("docker-compose.yml.j2")
        compose_content = template.render(
            version=self.config.version,
            port=self.config.port,
            db_password=self.config.db_password
        )
        compose_path = Path.home() / "odoo-installer" / "docker" / "docker-compose.yml"
        compose_path.parent.mkdir(parents=True, exist_ok=True)
        compose_path.write_text(compose_content)
        self.rollback.track_file(str(compose_path))
