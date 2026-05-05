from core.executor import Executor
from core.rollback import RollbackManager
from core.logger import log
from core.config import OdooConfig
from pathlib import Path
import croniter
import shutil

class BackupManager:
    def __init__(self, config: OdooConfig, rollback: RollbackManager):
        self.config = config
        self.rollback = rollback
        self.backup_dir = Path.home() / "odoo-installer" / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    def setup(self):
        if not self.config.backup_enabled:
            return
        log.info("Setting up backup system...")
        try:
            self._create_backup_scripts()
            self._configure_cron()
            log.info("Backup system configured successfully")
        except Exception as e:
            log.error(f"Backup setup failed: {e}")
            raise
    
    def _create_backup_scripts(self):
        backup_script = self.backup_dir / "backup.sh"
        script_content = f"""#!/bin/bash
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="{self.backup_dir}"
DB_NAME="odoo{self.config.version}"
FILENAME="${{BACKUP_DIR}}/db_${{TIMESTAMP}}.sql"

sudo -u postgres pg_dump ${{DB_NAME}} > "${{FILENAME}}"
gzip "${{FILENAME}}"

# Rotate old backups (keep last 7 days)
find "${{BACKUP_DIR}}" -name "db_*.sql.gz" -mtime +7 -delete
"""
        backup_script.write_text(script_content)
        backup_script.chmod(0o755)
        self.rollback.track_file(str(backup_script))
    
    def _configure_cron(self):
        cron_entry = f"0 2 * * * {self.backup_dir / 'backup.sh'} > /dev/null 2>&1"
        Executor.run(f'(crontab -l 2>/dev/null; echo "{cron_entry}") | crontab -', check=False)
    
    def create_backup(self):
        log.info("Creating backup...")
        Executor.run(str(self.backup_dir / "backup.sh"))
    
    def restore_backup(self, backup_file: str):
        log.info(f"Restoring from {backup_file}...")
        Executor.run(f"gunzip -c {backup_file} | sudo -u postgres psql odoo{self.config.version}", check=False)
