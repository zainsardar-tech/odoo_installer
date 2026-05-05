# Troubleshooting Guide

## Common Issues

### PostgreSQL Connection Failed
**Symptom**: Odoo fails to connect to PostgreSQL
**Solution**:
```bash
sudo -u postgres psql -c "\du"  # Check if odoo user exists
sudo systemctl status postgresql  # Check if PostgreSQL is running
```

### Port Already in Use
**Symptom**: `Address already in use` error
**Solution**:
```bash
sudo netstat -tulpn | grep 8069  # Find process using port
sudo kill <PID>  # Kill the process
```

### Permission Denied Errors
**Symptom**: Access denied when running Odoo
**Solution**:
```bash
sudo chown -R odoo:odoo /home/<user>/odoo<version>
sudo chmod -R 755 /home/<user>/odoo<version>
```

### Python Dependencies Missing
**Symptom**: ImportError or ModuleNotFoundError
**Solution**:
```bash
cd /home/<user>/odoo<version>
source venv/bin/activate
pip install -r requirements.txt
```

### Nginx Configuration Error
**Symptom**: `nginx: configuration file test failed`
**Solution**:
```bash
sudo nginx -t  # Check configuration syntax
sudo tail -f /var/log/nginx/error.log  # Check error logs
```

### SSL Certificate Issues
**Symptom**: Certbot fails to obtain certificate
**Solution**:
- Ensure domain DNS points to server IP
- Ensure ports 80 and 443 are open
- Check firewall: `sudo ufw status`

### Odoo Service Won't Start
**Symptom**: `systemctl start odoo<version>` fails
**Solution**:
```bash
sudo journalctl -u odoo<version> -n 50  # Check service logs
sudo systemctl daemon-reload  # Reload systemd
```

### Rollback Installation
If installation fails and you need to undo changes:
```bash
python3 installer.py  # The installer will prompt for rollback
```

### Check Installation State
View what was installed:
```bash
cat ~/odoo-installer/state/install_state.json
```

### Complete Uninstall
See [Uninstall Guide](uninstall.md) for complete removal instructions.
