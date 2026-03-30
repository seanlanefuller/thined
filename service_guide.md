# Running Thined as a System Service

To keep the Thined web editor running in the background and ensure it starts automatically when your system boots, you can create a `systemd` service.

## 1. Create a Service File
Create a new file named `thined.service` in `/etc/systemd/system/`. You will need `sudo` privileges.

```ini
[Unit]
Description=Thined - Tiny BASIC Web Editor
After=network.target

[Service]
# Replace 'sean' with your actual username
User=sean
Group=sean

# Replace with the actual absolute path to your thined directory
WorkingDirectory=/home/sean/Desktop/Workspace/thined

# Command to start the server
ExecStart=/usr/bin/python3 ed.py -p 8080

Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

## 2. Install and Start the Service
Run the following commands in your terminal:

### Reload systemd to recognize the new service:
`sudo systemctl daemon-reload`

### Enable the service to start at boot:
`sudo systemctl enable thined`

### Start the service immediately:
`sudo systemctl start thined`

## 3. Managing the Service
- **Check status**: `sudo systemctl status thined`
- **Restart**: `sudo systemctl restart thined`
- **Stop**: `sudo systemctl stop thined`
- **View logs**: `journalctl -u thined -f`

## Important Notes
- **Paths**: Ensure all paths (Python executable, WorkingDirectory, and Script path) are absolute.
- **Port**: If you change the port in `ExecStart` (e.g., `-p 80`), make sure it doesn't conflict with other services like Apache or Nginx.
- **Permissions**: The user specified in the `[Service]` section must have read/write access to the `WorkingDirectory`.
