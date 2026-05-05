import typer
from manager.services import OdooServiceManager
from rich.console import Console

app = typer.Typer(help="Odoo Manager - Manage your Odoo installations")
console = Console()
service_mgr = OdooServiceManager()

@app.command()
def start(version: str = typer.Argument(..., help="Odoo version")):
    """Start Odoo service"""
    service_mgr.start(version)

@app.command()
def stop(version: str = typer.Argument(..., help="Odoo version")):
    """Stop Odoo service"""
    service_mgr.stop(version)

@app.command()
def restart(version: str = typer.Argument(..., help="Odoo version")):
    """Restart Odoo service"""
    service_mgr.restart(version)

@app.command()
def status(version: str = typer.Argument(..., help="Odoo version")):
    """Check Odoo service status"""
    service_mgr.status(version)

@app.command()
def backup(version: str = typer.Argument(..., help="Odoo version")):
    """Create backup"""
    service_mgr.backup(version)

@app.command()
def logs(version: str = typer.Argument(..., help="Odoo version"), 
         lines: int = typer.Option(50, "--lines", "-n", help="Number of lines")):
    """View Odoo logs"""
    service_mgr.logs(version, lines)

@app.command()
def list():
    """List all Odoo installations"""
    service_mgr.list_installations()

if __name__ == "__main__":
    app()
