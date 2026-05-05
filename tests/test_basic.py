import pytest
from pathlib import Path
import sys
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

def test_project_structure():
    """Test that all required files exist"""
    base = Path(__file__).parent.parent
    required_files = [
        "bootstrap.sh",
        "installer.py",
        "requirements.txt",
        "core/detector.py",
        "core/executor.py",
        "core/logger.py",
        "core/rollback.py",
        "core/validators.py",
        "core/config.py",
        "ui/prompts.py",
        "ui/progress.py",
        "installers/postgresql.py",
        "installers/odoo.py",
        "installers/nginx.py",
        "installers/ssl.py",
        "installers/security.py",
        "installers/backups.py",
        "installers/docker.py",
        "installers/devtools.py",
        "manager/cli.py",
        "manager/services.py",
        "templates/odoo.conf.j2",
        "templates/nginx.conf.j2",
        "templates/systemd.service.j2",
        "README.md"
    ]
    for f in required_files:
        assert (base / f).exists(), f"Missing required file: {f}"

def test_imports():
    """Test that core modules can be imported"""
    try:
        from core.detector import SystemDetector
        from core.config import OdooConfig, ConfigManager
        from core.validators import Validators
    except ImportError as e:
        pytest.fail(f"Import error: {e}")

def test_validators():
    """Test input validators"""
    from core.validators import Validators
    
    assert Validators.validate_port(8069) == True
    assert Validators.validate_port(0) == False
    assert Validators.validate_port(70000) == False
    
    assert Validators.validate_password("Test12345678") == True
    assert Validators.validate_password("weak") == False
    
    assert Validators.validate_domain("example.com") == True
    assert Validators.validate_domain("invalid") == False
