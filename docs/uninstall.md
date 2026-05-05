# Uninstall Guide

## Complete Removal

### Option 1: Use Installer Rollback
If you have the installer state file:
```bash
python3 installer.py  # Will detect failed install and offer rollback
```

### Option 2: Manual Removal

#### 1. Stop and Remove Services
```bash
sudo systemctl stop odoo14 odoo15 odoo16 odoo17 odoo18
sudo systemctl disable odoo14 odoo15 odoo16 odoo17 odoo18
sudo rm /etc/systemd/system/odoo*.service
sudo systemctl daemon-reload
```

#### 2. Remove Odoo Installations
```bash
rm -rf ~/odoo14 ~/odoo15 ~/odoo16 ~/odoo17 ~/odoo18
rm -rf ~/odoo
```

#### 3. Remove PostgreSQL
```bash
sudo apt-get remove --purge postgresql* -y
sudo rm -rf /var/lib/postgresql/
sudo rm -rf /etc/postgresql/
```

#### 4. Remove Nginx Configuration
```bash
sudo apt-get remove --purge nginx* -y
sudo rm -rf /etc/nginx/
```

#### 5. Remove Firewall Rules
```bash
sudo ufw disable
sudo ufw reset
```

#### 6. Remove Odoo User
```bash
sudo userdel -r odoo
```

#### 7. Clean Up Installer
```bash
rm -rf ~/odoo-installer
```

#### 8. Remove Docker (if installed)
```bash
sudo apt-get remove --purge docker* -y
sudo rm -rf /var/lib/docker
```

## Partial Removal

To remove only specific components:

### Remove Specific Odoo Version
```bash
sudo systemctl stop odoo17
sudo systemctl disable odoo17
sudo rm /etc/systemd/system/odoo17.service
rm -rf ~/odoo17
```

### Remove Only PostgreSQL
```bash
sudo systemctl stop postgresql
sudo apt-get remove --purge postgresql* -y
```

## Verify Clean State
```bash
ps aux | grep odoo
systemctl list-units | grep odoo
dpkg -l | grep postgresql
dpkg -l | grep nginx
```
