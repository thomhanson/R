# Remote Action Programs (RAP) - Multi-Machine Dispatcher
## Setup Guide

**NEW:** User-based profiles & multi-machine targeting!

### Architecture

```
RAD_R_action_maker.py (One Controller)  ──HTTP POST──→  Multiple MAL.py Servers
   - thoma.json (machine list)             (6 different computers)
   - dispatch to: one, group, or all       - Listen on port 5555
```

### Features

✅ **User Profiles** - Each user gets `username.json` (e.g., `thoma.json`)  
✅ **Machine Groups** - Organize machines into groups (office_pcs, lab_machines, etc.)  
✅ **Multi-Targeting** - Execute action to:
  - **All machines** at once
  - **Specific group** (office_pcs only)
  - **Single machine** (individual control)

✅ **Status Dashboard** - See all machines online/offline with action counts  
✅ **Persistent** - Profiles saved, changes stick

---

## How to Use

### 1. Start Remote Servers (on each of 6 machines)

```bash
python MAL.py
```

Each MAL.py listens on `0.0.0.0:5555`

### 2. Controller: Define Actions

On your controller machine, run:

```bash
python RAD_R_action_maker.py
```

Select **"1. Create new action"** to define reusable actions:
- `take_screenshot`
- `install_module`
- Custom commands, etc.

### 3. Controller: Add Your Machines

Option **"6. Manage machines & groups"**:

**Add machines:**
1. Machine 1: `office-pc-1` (192.168.1.100:5555)
2. Machine 2: `office-pc-2` (192.168.1.101:5555)
3. Machine 3: `lab-pc-1` (192.168.2.50:5555)
...etc for all 6 machines

**Create groups:**
- Group: `office_pcs` → office-pc-1, office-pc-2
- Group: `lab_machines` → lab-pc-1, lab-pc-2

### 4. Controller: Check Status

Option **"7. Status dashboard"** - see:
```
✓ ONLINE (5):
  • office-pc-1 (192.168.1.100:5555) [Group: office_pcs] - 3 actions
  • office-pc-2 (192.168.1.101:5555) [Group: office_pcs] - 3 actions
  ...

✗ OFFLINE (1):
  • lab-pc-3 (192.168.2.52:5555) [Group: lab_machines]

GROUPS:
  • office_pcs: 2/2 online
  • lab_machines: 1/2 online

TOTAL: 5 online, 1 offline out of 6
```

### 5. Execute Actions

Option **"8. Execute action (to one, group, or ALL)"**:

**Example 1: All machines take screenshot**
```
Target type: 1 (ALL machines)
Select action: take_screenshot
↓
Executes on all 6 machines simultaneously
Shows results for each
```

**Example 2: Office PCs only**
```
Target type: 2 (GROUP)
Select group: office_pcs
Select action: install_module
↓
Executes on office-pc-1 and office-pc-2 only
Lab machines untouched
```

**Example 3: Single machine**
```
Target type: 3 (ONE machine)
Select machine: lab-pc-1
Select action: take_screenshot
↓
Executes on lab-pc-1 only
```

### Execution Summary

After execution, you see:
```
╔ EXECUTION SUMMARY

Success: 5/6
  ✓ office-pc-1: Action take_screenshot executed
  ✓ office-pc-2: Action take_screenshot executed
  ✓ lab-pc-1: Action take_screenshot executed
  ✗ lab-pc-3: Connection refused
```

---

## Profile Files

Profiles are saved as `username.json`:

```json
{
  "machines": {
    "office-pc-1": {
      "ip": "192.168.1.100",
      "port": 5555,
      "group": "office_pcs"
    },
    "lab-pc-1": {
      "ip": "192.168.2.50",
      "port": 5555,
      "group": "lab_machines"
    }
  },
  "groups": {
    "office_pcs": ["office-pc-1", "office-pc-2"],
    "lab_machines": ["lab-pc-1", "lab-pc-2", "lab-pc-3"]
  }
}
```

---

## Real-World Example: 6 Computers

```
CONTROLLER (thoma.json)
├── office_pcs group
│   ├── office-pc-1 (192.168.1.100)
│   ├── office-pc-2 (192.168.1.101)
│   └── office-pc-3 (192.168.1.102)
└── lab_machines group
    ├── lab-pc-1 (192.168.2.50)
    ├── lab-pc-2 (192.168.2.51)
    └── lab-pc-3 (192.168.2.52)

WORKFLOW:
1. Deploy MAL.py to all 6 machines
2. Run RAD_R_action_maker.py on controller
3. Add all 6 machines
4. Create office_pcs and lab_machines groups
5. Execute "system_check" action to ALL → runs on all 6
6. Execute "install_software" to office_pcs → runs on 3 only
7. Execute "take_screenshot" to lab-pc-1 → runs on 1 machine
```

---

## HTTP API (for direct calls)

### POST / - Execute Action

```bash
curl -X POST http://192.168.1.100:5555/ \
  -H "Content-Type: application/json" \
  -d '{"action": "take_screenshot", "params": {"mode": "all"}}'
```

### GET /list - List Actions

```bash
curl http://192.168.1.100:5555/list
```

### GET /health - Check if online

```bash
curl http://192.168.1.100:5555/health
```

---

## Network Scenarios

### Local Network (LAN)
- All machines on same WiFi/Ethernet
- Use internal IPs: `192.168.x.x`
- Direct targeting

### Mixed Network (LAN + WAN)
- Some machines local, some remote
- Use local IPs for LAN machines
- Use public IP for remote machines
- Enable port forwarding if remote

### Cloud Deployment
- Deploy MAL.py on cloud instance
- Connect from anywhere
- Use public IP/domain name
- Ensure firewall allows port 5555

---

## Troubleshooting

**"Connection refused" on some machines**
- Check firewall settings
- Verify MAL.py is running
- Check IP address is correct
- Ping target machine first

**Profile not loading**
- Profile should auto-create as `username.json`
- Check file permissions
- Delete and recreate if corrupted

**Actions not synced across machines**
- Define actions in RAD_R_action_maker.py (creates `rad_actions.json`)
- Copy `rad_actions.json` to each remote machine's directory
- Or restart MAL.py to detect changes

---

## Security Notes

⚠️ **WARNING**: This system allows remote command execution
- Only use on trusted networks
- Use firewall rules to restrict access
- Don't expose port 5555 to untrusted networks
- Consider VPN for WAN connections
- Consider adding authentication layer

---

**RAP Multi-Machine System Ready!** 🚀
