import logging
from rich.console import Console
from rich.logging import RichHandler
from pathlib import Path

console = Console()
log = logging.getLogger("odoo_installer")
log.setLevel(logging.DEBUG)

log_dir = Path.home() / "odoo-installer" / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

fh = logging.FileHandler(log_dir / "installer.log")
fh.setLevel(logging.DEBUG)
fh.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))

rh = RichHandler(console=console, show_time=False, show_path=False)
rh.setLevel(logging.INFO)

log.addHandler(fh)
log.addHandler(rh)
