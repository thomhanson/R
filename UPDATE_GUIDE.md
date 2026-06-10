# RAP Update System Guide

## How Updates Work

```
Each MAL.py (remote server)
  ↓
Auto-checks repository every hour
  ↓
If new version available: downloads & restarts with 30s countdown
  ↓
OR controller can manually trigger: RAD_R → check_versions → update all
```

## Setup Update Repository

### Option 1: GitHub (Recommended)

1. **Create a GitHub repository:**
   ```
   - Repository name: mal-repo
   - Add files: MAL.py, VERSION.txt
   ```

2. **Update `REPO_URL` in MAL.py:**
   ```python
   REPO_URL = "https://raw.githubusercontent.com/yourusername/mal-repo/main"
   ```

3. **When you update MAL.py:**
   - Update VERSION.txt (e.g., 1.0.0 → 1.0.1)
   - Push to GitHub
   - All machines auto-download & restart in 1 hour (or manually trigger)

### Option 2: Shared Network Folder

1. **Setup shared folder:**
   ```
   \\server\shared\mal-repo\
     ├── MAL.py
     └── VERSION.txt
   ```

2. **Update `REPO_URL` in MAL.py:**
   ```python
   REPO_URL = "file:///\\\\server\\shared\\mal-repo"
   ```

### Option 3: Local HTTP Server

1. **Run a simple HTTP server:**
   ```bash
   python -m http.server 8000  # from mal-repo folder
   ```

2. **Update `REPO_URL` in MAL.py:**
   ```python
   REPO_URL = "http://192.168.1.50:8000"
   ```

---

## Version Management

### Check Version Status

**Controller (RAD_R_action_maker.py):**
- Option 8: "Check & update versions"
- Shows which machines need updates
- Can trigger update on all at once

### Version Responses

Each machine returns:
```json
{
  "current": "1.0.0",
  "latest": "1.0.1",
  "update_available": true
}
```

### New Version Release Workflow

1. **Edit MAL.py** with new features/fixes

2. **Update VERSION.txt:**
   ```
   1.0.0  →  1.0.1
   ```

3. **Push to repository** (GitHub/folder/server)

4. **Machines will:**
   - Auto-detect update within 1 hour
   - Download new version
   - Backup old version (MAL_backup_1.0.0.py)
   - Restart with 30-second countdown notification
   - Come back online with new version

5. **Or manually trigger** (via controller)

---

## Endpoints for Version Management

### GET /version

Check version status of a machine:
```bash
curl http://192.168.1.100:5555/version
```

Response:
```json
{
  "status": "success",
  "current": "1.0.0",
  "latest": "1.0.1",
  "update_available": true
}
```

### GET /update

Trigger manual update on a machine:
```bash
curl http://192.168.1.100:5555/update
```

Response:
```json
{
  "status": "update_initiated",
  "message": "Server will restart after checking and downloading update",
  "restart_in_seconds": 30
}
```

---

## Auto-Update Behavior

- **Check interval:** Every 1 hour (configurable: `UPDATE_CHECK_INTERVAL` in MAL.py)
- **When update found:**
  - Downloads new MAL.py
  - Creates backup of current version
  - Waits 30 seconds (with countdown notification)
  - Restarts with new version
- **Network failures:**
  - Silently continues
  - Tries again next hour
  - No crashes or errors

---

## Rollback

If an update breaks things:

1. **Manual rollback:**
   ```bash
   copy MAL_backup_1.0.0.py MAL.py
   # Restart MAL.py manually
   ```

2. **Or revert in repository:**
   - Set VERSION.txt back to 1.0.0
   - Wait 1 hour or trigger manual update
   - Machines revert to 1.0.0

---

## Best Practices

✅ **Do:**
- Test MAL.py updates locally before pushing
- Always increment VERSION.txt
- Create meaningful commit messages
- Keep backups of working versions

❌ **Don't:**
- Push directly to REPO_URL without testing
- Change CURRENT_VERSION in MAL.py (auto-detected)
- Update during critical operations

---

## Troubleshooting

**Machines not updating:**
- Check `REPO_URL` is correct and accessible
- Verify VERSION.txt exists and has new version
- Check MAL.py for syntax errors
- Manually trigger update via controller

**Update downloaded but won't restart:**
- Check new MAL.py file for syntax errors
- Verify backup file was created
- Manual restart may be needed

**Stuck in update loop:**
- Update VERSION.txt to older version
- Machines will stop trying to update
- Restart servers manually

---

## Example: Multi-Machine Update

**Scenario:** Update 6 machines from v1.0.0 to v1.0.1

1. **Edit MAL.py** → add new feature
2. **Update VERSION.txt:** 1.0.0 → 1.0.1
3. **Push to GitHub**
4. **Controller → Option 8 (Check versions)**
   ```
   ✓ office-pc-1: Up to date (1.0.0)
   ✓ office-pc-2: Up to date (1.0.0)
   ⚠ lab-pc-1: UPDATE AVAILABLE (1.0.0 → 1.0.1)
   ⚠ lab-pc-2: UPDATE AVAILABLE (1.0.0 → 1.0.1)
   ...
   Update all? (y/n):
   ```
5. **Press 'y'** → all outdated machines get update
6. **Machines restart** (30s countdown visible on each machine)
7. **Status shows:** v1.0.1 on all machines

---

**Auto-Update System Ready!** 🚀
