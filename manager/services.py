from core.executor import Executor
from core.logger import log, console
from pathlib import Path
from rich.table import Table

class OdooServiceManager:
    def start(self, version: str):
        service_name = f"odoo{version}"
        log.info(f"Starting {service_name}...")
        Executor.run(f"systemctl start {service_name}", sudo=True, check=False)
        log.info(f"{service_name} started")
    
    def stop(self, version: str):
        service_name = f"odoo{version}"
        log.info(f"Stopping {service_name}...")
        Executor.run(f"systemctl stop {service_name}", sudo=True, check=False)
        log.info(f"{service_name} stopped")
    
    def restart(self, version: str):
        service_name = f"odoo{version}"
        log.info(f"Restarting {service_name}...")
        Executor.run(f"systemctl restart {service_name}", sudo=True, check=False)
    
    def status(self, version: str):
        service_name = f"odoo{version}"
        result = Executor.run(f"systemctl status {service_name}", sudo=True, capture=True, check=False)
        console.print(result.stdout)
    
    def backup(self, version: str):
        backup_script = Path.home() / "odoo-installer" / "backups" / "backup.sh"
        if backup_script.exists():
            Executor.run(str(backup_script))
            log.info("Backup completed")
        else:
            log.error("Backup script not found")
    
    def logs(self, version: str, lines: int = 50):
        log_file = Path.home() / f"odoo{version}" / "logs" / "odoo.log"
        if log_file.exists():
            Executor.run(f"tail -n {lines} {log_file}", check=False)
        else:
            log.warn("Log file not found")
    
    def list_installations(self):
        table = Table(title="Odoo Installations")
        table.add_column("Version", style="cyan")
        table.add_column("Path", style="green")
        table.add_column("Status", style="yellow")
        
        for v in ["14", "15", "16", "17", "18"]:
            path = Path.home() / f"odoo{v}"
            if path.exists():
                status_result = Executor.run(f"systemctl is-active odoo{v}", sudo=True, capture=True, check=False)
                status = status_result.stdout.strip() if status_result.stdout else "inactive"
                table.add_row(v, str(path), status)
        
        console.print(table)
