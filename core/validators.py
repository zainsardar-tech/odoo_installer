import re
from typing import Optional

class Validators:
    @staticmethod
    def validate_port(port: int) -> bool:
        return isinstance(port, int) and 1 <= port <= 65535
    
    @staticmethod
    def validate_password(pwd: str) -> bool:
        if len(pwd) < 12:
            return False
        if not any(c.isupper() for c in pwd):
            return False
        if not any(c.isdigit() for c in pwd):
            return False
        return True
    
    @staticmethod
    def validate_domain(domain: str) -> bool:
        if not domain:
            return False
        return re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain) is not None
    
    @staticmethod
    def validate_username(username: str) -> bool:
        return bool(re.match(r'^[a-z_][a-z0-9_-]*$', username))
    
    @staticmethod
    def validate_path(path: str) -> bool:
        from pathlib import Path
        try:
            p = Path(path)
            return p.is_absolute() or path.startswith("~")
        except Exception:
            return False
