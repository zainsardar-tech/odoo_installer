# Odoo Universal Installer

A fully automated, interactive, production-grade Odoo Installer & Management Tool for Ubuntu Linux.

## Features

- **Multi-Version Support**: Odoo 14, 15, 16, 17, 18, and nightly builds
- **Ubuntu Compatibility**: Supports Ubuntu 18.04 through 24.04+
- **Installation Modes**: Developer, Production, and Custom configurations
- **Interactive Wizard**: Beautiful TUI with Rich, InquirerPy, and Typer
- **IDE Integration**: Auto-generates PyCharm and VS Code configurations
- **Complete Management**: CLI tool for start/stop/backup/logs operations
- **Security Hardened**: Automatic firewall, fail2ban, and SSL configuration
- **Docker Support**: Optional containerized deployment
- **Automatic Rollback**: Smart state tracking and undo capabilities

## Quick Start

### Method 1: Hosted Bootstrap (Recommended)

```bash
curl -sSL https://example.com/install.sh | bash
```

### Method 2: Local Installation

```bash
git clone https://github.com/zainsardar-tech/odoo-installer.git
cd odoo-installer
python3 installer.py
```

## Installation Modes

### Developer Mode
- Optimized for PyCharm, VS Code, and debugging
- Installs debugpy, black, pylint, flake8, ipython
- Configures NodeJS, npm, less, rtlcss
- Sets up workspace structure for multiple Odoo versions

### Production Mode
- Security hardening (UFW, fail2ban)
- Nginx reverse proxy with optional SSL
- Systemd service configuration
- PostgreSQL optimization
- Automatic backups

### Custom Mode
- Full manual configuration of all components

## Workspace Structure (Developer Mode)

```
~/odoo/
├── odoo14/
├── odoo15/
├── odoo16/
├── odoo17/
├── custom-addons/
├── logs/
├── backups/
└── venvs/
```

## Management CLI

After installation, use the Odoo Manager:

```bash
# Start Odoo
python3 manager/cli.py start 17

# Stop Odoo
python3 manager/cli.py stop 17

# Check status
python3 manager/cli.py status 17

# View logs
python3 manager/cli.py logs 17 --lines 100

# Create backup
python3 manager/cli.py backup 17

# List all installations
python3 manager/cli.py list
```

## Requirements

- Ubuntu 18.04, 20.04, 22.04, or 24.04
- Python 3.11+
- Minimum 2GB RAM (4GB+ recommended)
- Internet connection

## Dependencies

The installer automatically installs:
- Rich (terminal UI)
- InquirerPy (interactive prompts)
- Typer (CLI framework)
- Pydantic (data validation)
- PyYAML (configuration)
- Jinja2 (templates)
- psutil (system detection)

## Documentation

See the `docs/` folder for:
- [Troubleshooting Guide](docs/troubleshooting.md)
- [Uninstall Guide](docs/uninstall.md)
- [Developer Guide](docs/developer-guide.md)
- [Backup/Restore Guide](docs/backup-restore.md)

## Project Structure

```
odoo-installer/
├── bootstrap.sh          # Hosted installer entry point
├── installer.py          # Main interactive installer
├── requirements.txt      # Python dependencies
├── core/                # Core system modules
│   ├── detector.py      # System detection
│   ├── executor.py      # Command execution
│   ├── logger.py        # Logging setup
│   ├── rollback.py      # Rollback engine
│   ├── validators.py    # Input validation
│   └── config.py        # Configuration management
├── ui/                  # User interface
│   ├── prompts.py       # Interactive prompts
│   └── progress.py      # Progress indicators
├── installers/          # Installation modules
│   ├── postgresql.py
│   ├── odoo.py
│   ├── nginx.py
│   ├── ssl.py
│   ├── security.py
│   ├── backups.py
│   ├── docker.py
│   └── devtools.py
├── manager/             # CLI management tool
│   ├── cli.py
│   └── services.py
├── templates/           # Configuration templates
├── state/               # Installation state tracking
├── logs/                # Installer logs
├── backups/             # Backup storage
└── docs/                # Documentation
```

## Author

**Zain Sardar**

## License

MIT License

## Contributing

Contributions welcome! Please read the developer guide before submitting PRs.

## Support

For issues and questions:
- GitHub Issues: https://github.com/zainsardar-tech/odoo-installer/issues
- Documentation: See `docs/` folder
