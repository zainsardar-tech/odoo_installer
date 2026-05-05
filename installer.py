#!/usr/bin/env python3
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import typer

console = Console()

def show_banner():
    banner = Panel.fit(
        "[bold blue]Odoo Universal Installer[/bold blue]\n"
        "[dim]Automated Odoo Installation & Management Tool[/dim]\n"
        "Version 1.0 | Supports Ubuntu 18.04 - 24.04+",
        border_style="blue"
    )
    console.print(banner)

def show_system_info(detector):
    info = detector.get_all_info()
    table = Table(title="System Information")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Ubuntu Version", info.get("ubuntu_version", "Unknown"))
    table.add_row("Architecture", info.get("arch", "Unknown"))
    table.add_row("RAM", f"{info.get('ram_gb', 0)} GB")
    table.add_row("Swap", f"{info.get('swap_gb', 0)} GB")
    table.add_row("PostgreSQL", "Installed" if info.get("postgresql", {}).get("installed") else "Not installed")
    table.add_row("NodeJS", info.get("nodejs_version") or "Not installed")
    
    console.print(table)

def run_installation():
    from core.detector import SystemDetector
    from core.rollback import RollbackManager
    from core.config import OdooConfig, ConfigManager
    from ui.prompts import UIPrompts
    from installers.postgresql import PostgreSQLInstaller
    from installers.odoo import OdooInstaller
    from installers.nginx import NginxInstaller
    from installers.ssl import SSLInstaller
    from installers.security import SecurityInstaller
    from installers.backups import BackupManager
    from installers.docker import DockerInstaller
    from installers.devtools import DevToolsInstaller
    
    show_banner()
    
    console.print("\n[bold]Step 1: Detecting System...[/bold]")
    detector = SystemDetector()
    show_system_info(detector)
    
    console.print("\n[bold]Step 2: Configuration[/bold]")
    prompts = UIPrompts()
    
    version = prompts.select_odoo_version()
    install_type = prompts.select_install_type()
    
    if version == "18":
        console.print("[yellow][WARNING][/yellow]")
        console.print("Odoo 18 stable release not detected.")
        console.print("Using official development branch.")
        console.print("Not recommended for production use.")
    
    port = 8069
    if 8069 in detector.detect_open_ports():
        port = 8070 if 8070 not in detector.detect_open_ports() else 8071
    
    config_dict = {
        "version": version,
        "port": port,
        "longpolling_port": port + 3,
        "db_user": "odoo",
        "db_password": prompts.password("Enter PostgreSQL password for Odoo user:"),
        "master_password": prompts.password("Enter Odoo master password:"),
        "addons_path": str(Path.home() / "odoo" / "custom-addons"),
        "install_type": install_type,
        "user": "odoo" if install_type == "production" else "root"
    }
    
    if install_type != "developer":
        config_dict["nginx_enabled"] = prompts.confirm("Install Nginx reverse proxy?", default=True)
        if config_dict["nginx_enabled"]:
            config_dict["domain"] = prompts.text("Enter domain (optional):", validate=False)
            config_dict["ssl_enabled"] = prompts.confirm("Enable SSL with Certbot?", default=False)
    
    if install_type == "developer":
        config_dict["install_docker"] = prompts.confirm("Install Docker support?", default=False)
    
    config = OdooConfig(**config_dict)
    config_mgr = ConfigManager()
    config_mgr.save(config)
    
    console.print("\n[bold]Installation Summary[/bold]")
    summary = Table()
    summary.add_column("Setting", style="cyan")
    summary.add_column("Value", style="green")
    summary.add_row("Odoo Version", version)
    summary.add_row("Mode", install_type)
    summary.add_row("PostgreSQL", f"{detector.detect_postgresql().get('version', '16')}")
    summary.add_row("Nginx", "Enabled" if config.nginx_enabled else "Disabled")
    summary.add_row("SSL", "Enabled" if config.ssl_enabled else "Disabled")
    summary.add_row("Port", str(port))
    summary.add_row("Install Path", str(Path.home() / f"odoo{version}"))
    console.print(summary)
    
    if not prompts.confirm("Proceed with installation?", default=True):
        console.print("[yellow]Installation cancelled[/yellow]")
        return
    
    rollback = RollbackManager()
    
    try:
        console.print("\n[bold]Step 3: Installing PostgreSQL...[/bold]")
        pg_installer = PostgreSQLInstaller(config, rollback)
        pg_installer.install()
        
        console.print("\n[bold]Step 4: Installing Odoo...[/bold]")
        odoo_installer = OdooInstaller(config, rollback)
        odoo_installer.install()
        
        if install_type == "developer":
            console.print("\n[bold]Step 5: Installing Development Tools...[/bold]")
            dev_installer = DevToolsInstaller(config, rollback)
            dev_installer.install()
        
        if install_type == "production":
            console.print("\n[bold]Step 6: Configuring Security...[/bold]")
            security = SecurityInstaller(config, rollback)
            security.install()
        
        if config.nginx_enabled:
            console.print("\n[bold]Step 7: Configuring Nginx...[/bold]")
            nginx = NginxInstaller(config, rollback)
            nginx.install()
        
        if config.ssl_enabled and config.domain:
            console.print("\n[bold]Step 8: Configuring SSL...[/bold]")
            ssl = SSLInstaller(config, rollback)
            ssl.install()
        
        if config.install_docker:
            console.print("\n[bold]Step 8: Installing Docker...[/bold]")
            docker = DockerInstaller(config, rollback)
            docker.install()
        
        console.print("\n[bold]Step 9: Setting up Backups...[/bold]")
        backup_mgr = BackupManager(config, rollback)
        backup_mgr.setup()
        
        console.print("\n[bold green]✓ Installation Completed Successfully![/bold green]")
        console.print(f"\nStart Odoo with: [cyan]python3 manager/cli.py start {version}[/cyan]")
        console.print(f"Or use: [cyan]odoo-manager start {version}[/cyan] (if installed globally)")
        
    except Exception as e:
        console.print(f"\n[bold red]Installation failed: {e}[/bold red]")
        if prompts.confirm("Attempt rollback?", default=True):
            rollback.rollback()
        sys.exit(1)

def main():
    if "--help" in sys.argv or "-h" in sys.argv:
        console.print("Odoo Universal Installer")
        console.print("Usage: python3 installer.py")
        console.print("\nOr use curl:")
        console.print("  curl -sSL https://example.com/install.sh | bash")
        return
    
    if len(sys.argv) > 1 and sys.argv[1] != "--interactive":
        console.print("[red]This installer requires interactive mode.[/red]")
        console.print("Run: python3 installer.py")
        return
    
    run_installation()

if __name__ == "__main__":
    main()
