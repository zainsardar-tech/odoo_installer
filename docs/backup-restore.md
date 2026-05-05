# Backup and Restore Guide

## Automatic Backups

The installer configures automatic daily backups at 2 AM when backup is enabled.

### Backup Location
```
~/odoo-installer/backups/
```

### Manual Backup

Using the CLI manager:
```bash
python3 manager/cli.py backup 17
```

Or directly:
```bash
~/odoo-installer/backups/backup.sh
```

### Backup Script Contents
The generated script (`~/odoo-installer/backups/backup.sh`):
- Creates timestamped SQL dump
- Compresses with gzip
- Rotates backups older than 7 days

## Restore Database

### List Available Backups
```bash
ls -lh ~/odoo-installer/backups/*.sql.gz
```

### Restore Process
```bash
# Stop Odoo service first
sudo systemctl stop odoo17

# Drop existing database (optional)
sudo -u postgres dropdb odoo17

# Create fresh database
sudo -u postgres createdb -O odoo odoo17

# Restore from backup
gunzip -c ~/odoo-installer/backups/db_20260505_020000.sql.gz | sudo -u postgres psql odoo17

# Start Odoo service
sudo systemctl start odoo17
```

## Backup Retention

Default: 7 days

To change retention period, edit the backup script:
```bash
nano ~/odoo-installer/backups/backup.sh
# Change: -mtime +7 to your preferred days
```

## Custom Backup Location

Edit configuration:
```bash
nano ~/odoo-installer/configs/install_config.yaml
# Add: backup_location: /your/custom/path
```

## Backup Verification

Check backup integrity:
```bash
gunzip -c backup_file.sql.gz | head -20  # Should show SQL statements
```

## Excluding Data

To exclude specific tables from backup:
```bash
sudo -u postgres pg_dump odoo17 --exclude-table=ir_attachment | gzip > backup.sql.gz
```

## Remote Backups

For remote backup storage, modify the backup script to include:
```bash
# Upload to remote server
scp backup.sql.gz user@remote:/backups/

# Or use cloud storage (rclone, aws cli, etc.)
```
