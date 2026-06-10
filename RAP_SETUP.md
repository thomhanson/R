# Remote Action Programs (RAP) - Setup Guide

## Architecture

```
RAD_R_action_maker.py  ─────HTTP POST────→  MAL.py (HTTP Server)
   (Client/Sender)                            (Remote Host/Receiver)
```

## How to Use

### 1. Start Remote Server (on target machine)

```bash
python MAL.py
```

Output:
```
╔════════════════════════════════════════╗
║  RAP HTTP Server Running on Port 5555   ║
╚════════════════════════════════════════╝

Endpoints:
  POST http://localhost:5555/ - Execute action
  GET  http://localhost:5555/list - List actions
  GET  http://localhost:5555/health - Server status

Press Ctrl+C to stop server...
```

The server is now listening for remote action requests.

### 2. Create Actions (on controller machine)

```bash
python RAD_R_action_maker.py
```

Select **"1. Create new action"** to define actions that can be executed remotely:

- **Name**: `take_screenshot`
- **Type**: `function`
- **Command**: `take_screenshots`
- **Parameters**: `mode` (type: str, default: all)

### 3. Connect to Remote Host

In RAD_R_action_maker.py:

1. Select **"6. Manage remote hosts"**
2. Select **"1. Add host"**
3. Enter:
   - Host name: `Office-PC`
   - IP address: `192.168.1.100` (or hostname)
   - Port: `5555` (default)

### 4. Execute Remote Action

In RAD_R_action_maker.py:

1. Select **"7. Execute remote action"**
2. Choose target host
3. Select action to execute
4. Results displayed instantly

## HTTP API Reference

### POST / - Execute Action

**Request:**
```json
{
  "action": "take_screenshot",
  "params": {
    "mode": "all"
  }
}
```

**Response:**
```json
{
  "status": "success",
  "action": "take_screenshot",
  "message": "Action take_screenshot executed"
}
```

### GET /list - List Available Actions

**Response:**
```json
{
  "status": "success",
  "actions": ["take_screenshot", "install_module"],
  "count": 2
}
```

### GET /health - Server Health Check

**Response:**
```json
{
  "status": "online",
  "port": 5555
}
```

## Network Deployment

### Local Network
- Machine A: `192.168.1.100:5555` (MAL.py server)
- Machine B: Connect via `RAD_R_action_maker.py`

### Internet (Port Forwarding)
- Configure router port forwarding to expose port 5555
- Connect using public IP or domain name
- Add firewall exceptions

### Cloud Server
- Deploy MAL.py on cloud instance (AWS, Azure, etc.)
- Connect from anywhere with internet access

## Example Workflow

```
1. Start MAL.py on target machine
   Server listening on port 5555

2. On controller: Run RAD_R_action_maker.py
   → Add host: 192.168.1.100:5555
   → Create action: "system_check"
   
3. Execute remote action:
   RAD_R_action_maker.py sends HTTP POST
   ↓
   MAL.py receives & executes action
   ↓
   Results sent back to RAD_R_action_maker.py
```

## Creating Custom Actions

Edit `rad_actions.json` or use RAD_R_action_maker.py to define:

```json
{
  "my_action": {
    "name": "my_action",
    "type": "function",
    "description": "My custom action",
    "command": "my_function_name",
    "parameters": {
      "param1": {
        "type": "str",
        "default": "value"
      }
    },
    "enabled": true
  }
}
```

## Troubleshooting

**Connection refused**
- Check firewall on target machine
- Verify MAL.py is running
- Check IP address and port

**Action not found**
- Ensure `rad_actions.json` exists on target
- Verify action name matches exactly
- Check if action is enabled

**Timeout**
- Network latency issue
- Target machine overloaded
- Firewall blocking connection

---

**RAP System Ready!** 🚀
