# Deployment Guide - Network Setup

This guide explains how to set up and access the Robotic Arm Control API from other computers on your local network.

## Table of Contents
1. [Finding Your Machine's Network IP](#finding-your-machines-network-ip)
2. [Firewall Configuration](#firewall-configuration)
3. [Accessing from Other Computers](#accessing-from-other-computers)
4. [Testing Network Connection](#testing-network-connection)
5. [Troubleshooting](#troubleshooting)
6. [Security Considerations](#security-considerations)

---

## Finding Your Machine's Network IP

### On Windows

1. **Open Command Prompt:**
   - Press `Win + R`
   - Type `cmd` and press Enter

2. **Find your IP address:**
   ```cmd
   ipconfig
   ```

3. **Look for your network adapter (Ethernet or WiFi):**
   ```
   Ethernet adapter Local Area Connection:
      IPv4 Address . . . . . . . . . . : 192.168.1.100
      Subnet Mask . . . . . . . . . . : 255.255.255.0

   OR

   Wireless LAN adapter WiFi:
      IPv4 Address . . . . . . . . . . : 192.168.0.50
      Subnet Mask . . . . . . . . . . : 255.255.255.0
   ```

4. **Note your IPv4 Address** - This is the IP you'll use to access the API from other computers

Example IP addresses:
- `192.168.1.100` - Common home network
- `192.168.0.1` - Common home network
- `10.0.0.x` - Corporate networks
- `172.16.x.x` - Corporate networks

### On Linux/Mac

```bash
# Show all network interfaces and IPs
ifconfig

# Or use:
ip addr show

# Look for inet address (not 127.0.0.1 which is localhost)
```

---

## Firewall Configuration

### Windows Firewall - Allow Python

1. **Open Windows Defender Firewall:**
   - Press `Win + I` to open Settings
   - Go to **Privacy & Security** → **Windows Security** → **Firewall & network protection**
   - Click **Allow an app through firewall**

2. **Click "Change settings"** (may require admin access)

3. **Click "Allow another app..."**

4. **Select Python.exe:**
   - Click **Browse**
   - Navigate to your Python installation
   - Typical locations:
     - `C:\Users\YourUsername\AppData\Local\Programs\Python\Python311\python.exe`
     - `C:\Program Files\Python311\python.exe`
   - Select it and click **Add**

5. **Make sure both "Private" and "Public" are checked** (or at least "Private")

6. **Click OK** to save

### Windows Firewall - Alternative Method (Allow Port 5000)

1. **Open Windows Defender Firewall with Advanced Security:**
   - Press `Win + R`
   - Type `wf.msc` and press Enter

2. **Click "Inbound Rules"** on the left

3. **Click "New Rule..."** on the right

4. **Rule Type: Port** → **Next**

5. **Protocol and Ports:**
   - Select **TCP**
   - Select **Specific local ports**
   - Enter: `5000`
   - Click **Next**

6. **Action: Allow the connection** → **Next**

7. **Profile:**
   - Check **Private** (and **Public** if needed)
   - Click **Next**

8. **Name:** Enter `Robotic Arm API` → **Finish**

### Mac Firewall

1. **Open System Preferences** → **Security & Privacy** → **Firewall**

2. **Click "Firewall Options..."**

3. **Allow Python:**
   - In the allowed apps list, add Python
   - Or just add port 5000 if you're running the server

### Linux Firewall (UFW)

```bash
# Allow port 5000
sudo ufw allow 5000/tcp

# Verify
sudo ufw status
```

---

## Accessing from Other Computers

### Step 1: Ensure Same Network

Make sure the computer you're accessing from is on the **same network** as the server:
- Connected to same WiFi network, OR
- Connected to same LAN cable, OR
- Connected to same corporate network

**Note:** These methods do NOT work across the internet or different networks/subnets.

### Step 2: Get the Server IP

On the server machine, get your IP address (see [Finding Your Machine's Network IP](#finding-your-machines-network-ip))

Example: `192.168.1.100`

### Step 3: Access the API

From another computer on the same network, use the server's IP:

```bash
# Health check (this is a good first test)
curl http://192.168.1.100:5000/api/v1/health

# Queue a command
curl -X POST http://192.168.1.100:5000/api/v1/arm/control \
  -H "Content-Type: application/json" \
  -d '{"ped":"p1","card":"c1","type":"move"}'

# Get queue status
curl http://192.168.1.100:5000/api/v1/queue/status
```

### Using a Web Browser

Open in any web browser (on same network):
```
http://192.168.1.100:5000/api/v1/health
```

You should see JSON output like:
```json
{
  "status": "success",
  "api_status": "healthy",
  "arm_status": "ready",
  ...
}
```

### Using Python Requests

```python
import requests

# Replace 192.168.1.100 with your server IP
BASE_URL = "http://192.168.1.100:5000/api/v1"

# Queue a command
response = requests.post(
    f"{BASE_URL}/arm/control",
    json={
        "ped": "pedestal1",
        "card": "card_A",
        "type": "move"
    }
)

print(response.json())
```

### Using JavaScript/Fetch

```javascript
const BASE_URL = "http://192.168.1.100:5000/api/v1";

// Queue a command
fetch(`${BASE_URL}/arm/control`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    ped: "pedestal1",
    card: "card_A",
    type: "move"
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## Testing Network Connection

### Test 1: Can You Ping the Server?

```bash
# Windows
ping 192.168.1.100

# Linux/Mac
ping 192.168.1.100
```

Expected output: `Reply from 192.168.1.100: bytes=32 time=xx ms`

If this fails, the computers aren't on the same network.

### Test 2: Is the API Socket Listening?

On server machine, check if port 5000 is open:

```bash
# Windows
netstat -an | find "5000"

# Linux/Mac
netstat -an | grep 5000
```

You should see: `TCP    0.0.0.0:5000    LISTENING`

### Test 3: Can You Connect to the Port?

From another computer, test the connection:

```bash
# Install telnet if needed
# Windows: Add-WindowsCapability -Online -Name "TelnetClient~~~~"

telnet 192.168.1.100 5000

# If successful, you'll see a blank screen (telnet connected)
# Press Ctrl+] then type 'quit' to exit
```

### Test 4: Simple HTTP Request

```bash
# Windows
curl http://192.168.1.100:5000/api/v1/health

# Linux/Mac (if curl not installed)
wget -q -O - http://192.168.1.100:5000/api/v1/health
```

Expected: JSON response from the health endpoint

---

## Network Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Your Network                             │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Server Machine (192.168.1.100:5000)    Other Machines      │
│  ┌────────────────────┐                  ┌──────────────┐   │
│  │ Flask API Server   │ ─── Network ─── │ Client       │   │
│  │ (listening on port │  (same LAN)     │ Computer 1   │   │
│  │ 5000)              │                  └──────────────┘   │
│  │                    │                                      │
│  │ ┌────────────────┐ │                  ┌──────────────┐   │
│  │ │ Request Queue  │ │                  │ Mobile       │   │
│  │ │                │ │ ────────────────  │ Device       │   │
│  │ │ Arm Controller │ │                  │ (WiFi)       │   │
│  │ └────────────────┘ │                  └──────────────┘   │
│  │                    │                                      │
│  │ Logs directory:    │                  ┌──────────────┐   │
│  │ • api_calls.log    │                  │ Another PC   │   │
│  │ • execution.log    │ ────────────────  │ (same LAN)   │   │
│  │ • queue_status.log │                  └──────────────┘   │
│  │ • errors.log       │                                      │
│  └────────────────────┘                                      │
│                                                               │
│  Internet Connection (port 5000 not accessible)              │
│           ▼ (blocked at router)                              │
│  ┌──────────────────────┐                                    │
│  │ Remote Computer      │                                    │
│  │ CANNOT access API    │                                    │
│  └──────────────────────┘                                    │
└─────────────────────────────────────────────────────────────┘
```

**Important:** The API is only accessible from computers on the **same local network**. It is NOT accessible from the internet.

---

## Troubleshooting

### Problem: "Connection refused" or "Cannot connect"

**Solutions:**
1. Check firewall settings (see [Firewall Configuration](#firewall-configuration))
2. Verify API server is running: `python run.py` on server machine
3. Check if port 5000 is open: `netstat -an | find "5000"` (Windows)
4. Try pinging server: `ping 192.168.1.100`
5. Verify you're using the correct IP address

### Problem: "Network is unreachable"

**Solutions:**
1. Ensure both computers are on the same WiFi/network
2. Check IP address is correct: `ipconfig`
3. Check network connection is active
4. Restart network adapter if needed

### Problem: requests work locally but not from other computers

**Solutions:**
1. Check firewall is allowing Python.exe
2. Verify you're not using `localhost` or `127.0.0.1` from other computers
3. Use the actual machine IP address (e.g., `192.168.1.100`)
4. Make sure port 5000 is open in firewall

### Problem: "Timeout" when accessing from another computer

**Solutions:**
1. Server might be too busy - check queue status
2. Network latency - add timeout to requests
3. Firewall blocking the connection - check firewall rules
4. Network path is broken - test with `ping`

### Problem: Works from one computer but not another

**Solutions:**
1. Check both are on same network (WiFi vs Ethernet)
2. Verify both have network connectivity (`ping 8.8.8.8`)
3. Check if second computer has firewall blocking access
4. Try disabling Windows Firewall temporarily to test

---

## Security Considerations

### Local Network Security

⚠️ **Important:** This API is designed for use on **trusted local networks only**.

**Security Features:**
- Input validation on all parameters
- Request size limits (10KB max)
- Request timeout enforcement
- Duplicate request prevention
- Comprehensive error logging

**What is NOT implemented (for local network only):**
- Authentication/Authorization
- HTTPS/TLS encryption
- Rate limiting per IP
- Request signing

### Best Practices

1. **Use on trusted networks only:**
   - Home networks
   - Corporate LAN
   - Lab/testing environments
   - NOT on public WiFi

2. **Firewall protection:**
   - Allow connections only from known IPs (if possible)
   - Block external internet access to port 5000
   - Use router firewall to restrict access

3. **Network segmentation:**
   - Keep arm on separate network if possible
   - Use VPN for remote access (with modification)

4. **Monitoring:**
   - Regularly check API logs
   - Monitor queue status
   - Watch for unusual activity

```bash
# Monitor logs in real-time
tail -f logs/api_calls.log
tail -f logs/errors.log
```

### Securing with a Reverse Proxy (Advanced)

For more security, use Nginx as a reverse proxy with authentication:

```nginx
server {
    listen 80;
    server_name 192.168.1.100;

    auth_basic "Robotic Arm API";
    auth_basic_user_file /etc/nginx/.htpasswd;

    location / {
        proxy_pass http://127.0.0.1:5000;
    }
}
```

---

## Production Deployment

### Using Gunicorn

For production environments:

```bash
# Install Gunicorn
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

### Environment Variables

```bash
# Windows
set FLASK_ENV=production
set FLASK_HOST=0.0.0.0
set FLASK_PORT=5000

# Linux/Mac
export FLASK_ENV=production
export FLASK_HOST=0.0.0.0
export FLASK_PORT=5000
```

### Systemd Service (Linux)

Create `/etc/systemd/system/robotic-arm-api.service`:

```ini
[Unit]
Description=Robotic Arm Control API
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/interactRobot
ExecStart=/usr/bin/python3 /home/pi/interactRobot/run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable robotic-arm-api
sudo systemctl start robotic-arm-api
sudo systemctl status robotic-arm-api
```

---

## Additional Resources

- [README.md](README.md) - Quick start and features
- [API.md](API.md) - Complete API reference
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design details

