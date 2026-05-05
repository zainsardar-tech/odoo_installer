import yaml
from pathlib import Path
from pydantic import BaseModel, Field, validator
from typing import Dict, Any, Optional

class OdooConfig(BaseModel):
    version: str
    port: int = 8069
    longpolling_port: int = 8072
    db_user: str = "odoo"
    db_password: str
    master_password: str
    addons_path: str
    install_type: str = "developer"
    domain: Optional[str] = None
    ssl_enabled: bool = False
    nginx_enabled: bool = False
    install_docker: bool = False
    backup_enabled: bool = True
    user: str = "odoo"
    
    @validator('port', 'longpolling_port')
    def validate_ports(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError(f'Port must be between 1 and 65535')
        return v

class ConfigManager:
    def __init__(self, config_path: Path = None):
        self.config_path = config_path or Path.home() / "odoo-installer" / "configs" / "install_config.yaml"
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
    
    def save(self, config: OdooConfig):
        with open(self.config_path, "w") as f:
            yaml.dump(config.dict(exclude_none=True), f, default_flow_style=False)
    
    def load(self) -> Dict[str, Any]:
        if self.config_path.exists():
            with open(self.config_path) as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def load_or_create(self, config_dict: Dict[str, Any]) -> OdooConfig:
        return OdooConfig(**config_dict)
