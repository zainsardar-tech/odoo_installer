# Developer Guide

## Project Architecture

The Odoo Installer is built with modular Python architecture:

### Core Modules (`core/`)
- **detector.py**: System detection (OS, RAM, ports, versions)
- **executor.py**: Safe command execution wrapper
- **logger.py**: Rich logging setup
- **rollback.py**: Installation state tracking and rollback
- **validators.py**: Input validation
- **config.py**: Pydantic-based configuration management

### UI Modules (`ui/`)
- **prompts.py**: InquirerPy interactive prompts
- **progress.py**: Rich progress bars
- **themes.py**: Terminal color themes

### Installers (`installers/`)
- **postgresql.py**: PostgreSQL installation and configuration
- **odoo.py**: Odoo source, venv, and service setup
- **nginx.py**: Nginx reverse proxy configuration
- **ssl.py**: Certbot SSL certificate setup
- **security.py**: UFW, fail2ban hardening
- **backups.py**: Backup scripts and cron jobs
- **docker.py**: Docker and Docker Compose setup
- **devtools.py**: IDE configs, NodeJS, dev packages

### Manager (`manager/`)
- **cli.py**: Typer CLI entry point
- **services.py**: Service management (start/stop/backup/logs)

## Adding New Features

### Adding a New Installer Module

1. Create new file in `installers/`:
```python
from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from core.config import OdooConfig

class NewFeatureInstaller:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
    
    def install(self):
        log.info("Installing new feature...")
        # Implementation here
        self.rollback.track_package("package-name")
```

2. Import and call in `installer.py`

### Adding New UI Prompts

Edit `ui/prompts.py`:
```python
@staticmethod
def new_prompt():
    return inquirer.select(
        message="New option:",
        choices=["Option 1", "Option 2"]
    ).execute()
```

## Configuration

The installer uses YAML config stored at:
```
~/odoo-installer/configs/install_config.yaml
```

Pydantic model in `core/config.py` validates all settings.

## Testing

Run tests:
```bash
cd /home/zain-sardar/Desktop/odoo_installer
python3 -m pytest tests/
```

## Contributing

1. Fork the repository
2. Create feature branch
3. Follow existing code style
4. Add tests for new features
5. Submit pull request

## Debugging

Enable debug logging:
```python
import logging
logging.getLogger("odoo_installer").setLevel(logging.DEBUG)
```

Check logs:
```bash
tail -f ~/odoo-installer/logs/installer.log
```
