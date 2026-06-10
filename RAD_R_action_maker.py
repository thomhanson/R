import json
import os
import sys
import time
import urllib.request
import urllib.error
import getpass

"""
RAD_R_Action_Maker - Multi-Machine Remote Action Dispatcher
User-based profiles: thoma.json, john.json, etc.
Group-based targeting: broadcast to all, group, or single machine
"""

ACTIONS_FILE = "rad_actions.json"

def get_profile_filename():
    """Get profile filename based on current user."""
    username = getpass.getuser()
    return f"{username}.json"

def load_profile():
    """Load user profile with machines and groups."""
    profile_file = get_profile_filename()
    if os.path.exists(profile_file):
        with open(profile_file, 'r') as f:
            return json.load(f)
    return {"machines": {}, "groups": {}}

def save_profile(profile):
    """Save profile to user-named JSON file."""
    profile_file = get_profile_filename()
    with open(profile_file, 'w') as f:
        json.dump(profile, f, indent=2)
    print(f"Profile saved to {profile_file}")


def send_remote_action(host: str, port: int, action_name: str, **params):
    """Send action command to remote MAL.py instance via HTTP."""
    try:
        url = f"http://{host}:{port}/"
        data = {
            "action": action_name,
            "params": params
        }
        
        json_data = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=json_data, method='POST')
        req.add_header('Content-Type', 'application/json')
        
        with urllib.request.urlopen(req, timeout=5) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result
    except Exception as e:
        return {"status": "error", "message": str(e)}

def check_remote_health(host: str, port: int):
    """Check if remote MAL.py server is online."""
    try:
        url = f"http://{host}:{port}/health"
        with urllib.request.urlopen(url, timeout=3) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data.get('status') == 'online'
    except Exception:
        return False

def list_remote_actions(host: str, port: int):
    """List actions available on remote machine."""
    try:
        url = f"http://{host}:{port}/list"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except Exception as e:
        return {"status": "error", "message": str(e)}

def get_remote_version(host: str, port: int):
    """Get version info from remote machine."""
    try:
        url = f"http://{host}:{port}/version"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except Exception as e:
        return {"status": "error", "current": "unknown", "latest": "unknown"}

def trigger_remote_update(host: str, port: int):
    """Trigger update on remote machine."""
    try:
        url = f"http://{host}:{port}/update"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except Exception as e:
        return {"status": "error", "message": str(e)}

def load_actions():
    """Load existing actions from file."""
    if os.path.exists(ACTIONS_FILE):
        with open(ACTIONS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_actions(actions):
    """Save actions to file."""
    with open(ACTIONS_FILE, 'w') as f:
        json.dump(actions, f, indent=2)
    print(f"Actions saved to {ACTIONS_FILE}")

def create_action():
    """Create a new action definition."""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=== CREATE NEW ACTION ===\n")
    
    name = input("Enter action name (e.g., 'take_screenshot'): ").strip()
    if not name:
        print("ERROR: Action name cannot be empty")
        return
    
    action_type = input("Enter action type (function/script/cmd): ").strip().lower()
    if action_type not in ['function', 'script', 'cmd']:
        print("ERROR: Invalid action type")
        return
    
    description = input("Enter description: ").strip()
    
    # Build parameters
    params = {}
    print("\nEnter parameters (leave empty to finish):")
    while True:
        param_name = input(f"Parameter name: ").strip()
        if not param_name:
            break
        param_type = input(f"Parameter type (str/int/bool/list): ").strip()
        param_default = input(f"Default value (optional): ").strip()
        params[param_name] = {
            "type": param_type,
            "default": param_default if param_default else None
        }
    
    # Build command/function
    if action_type == 'function':
        command = input("Enter function name to call: ").strip()
    elif action_type == 'script':
        command = input("Enter script path: ").strip()
    else:
        command = input("Enter command: ").strip()
    
    action = {
        "name": name,
        "type": action_type,
        "description": description,
        "command": command,
        "parameters": params,
        "enabled": True
    }
    
    actions = load_actions()
    actions[name] = action
    save_actions(actions)
    print(f"\nAction '{name}' created successfully!")

def list_actions():
    """List all actions."""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=== AVAILABLE ACTIONS ===\n")
    
    actions = load_actions()
    if not actions:
        print("No actions defined yet.")
        return
    
    for i, (name, action) in enumerate(actions.items(), 1):
        status = "✓ ENABLED" if action.get('enabled') else "✗ DISABLED"
        print(f"{i}. [{status}] {name}")
        print(f"   Type: {action.get('type')}")
        print(f"   Description: {action.get('description')}")
        print(f"   Command: {action.get('command')}")
        if action.get('parameters'):
            print(f"   Parameters: {', '.join(action.get('parameters').keys())}")
        print()

def edit_action():
    """Edit an existing action."""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=== EDIT ACTION ===\n")
    
    actions = load_actions()
    if not actions:
        print("No actions to edit.")
        return
    
    print("Available actions:")
    for i, name in enumerate(actions.keys(), 1):
        print(f"{i}. {name}")
    
    choice = input("\nEnter action name to edit: ").strip()
    if choice not in actions:
        print("ERROR: Action not found")
        return
    
    action = actions[choice]
    print(f"\nEditing: {choice}")
    print("Leave blank to skip field\n")
    
    new_desc = input(f"Description [{action.get('description')}]: ").strip()
    if new_desc:
        action['description'] = new_desc
    
    new_cmd = input(f"Command [{action.get('command')}]: ").strip()
    if new_cmd:
        action['command'] = new_cmd
    
    toggle = input(f"Toggle enabled? (y/n) [current: {action.get('enabled')}]: ").strip().lower()
    if toggle == 'y':
        action['enabled'] = not action.get('enabled')
    
    actions[choice] = action
    save_actions(actions)
    print(f"Action '{choice}' updated!")

def delete_action():
    """Delete an action."""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=== DELETE ACTION ===\n")
    
    actions = load_actions()
    if not actions:
        print("No actions to delete.")
        return
    
    print("Available actions:")
    for i, name in enumerate(actions.keys(), 1):
        print(f"{i}. {name}")
    
    choice = input("\nEnter action name to delete: ").strip()
    if choice not in actions:
        print("ERROR: Action not found")
        return
    
    confirm = input(f"Delete '{choice}'? (y/n): ").strip().lower()
    if confirm == 'y':
        del actions[choice]
        save_actions(actions)
        print(f"Action '{choice}' deleted!")
    else:
        print("Cancelled.")

def export_template():
    """Export a template for actions.json."""
    template = {
        "take_screenshot": {
            "name": "take_screenshot",
            "type": "function",
            "description": "Take a screenshot of specified monitor",
            "command": "take_screenshots",
            "parameters": {
                "mode": {
                    "type": "str",
                    "default": "all"
                }
            },
            "enabled": True
        },
        "install_module": {
            "name": "install_module",
            "type": "function",
            "description": "Install a Python module or download a file",
            "command": "install",
            "parameters": {
                "target": {
                    "type": "str",
                    "default": None
                },
                "filename": {
                    "type": "str",
                    "default": None
                }
            },
            "enabled": True
        },
        "execute_command": {
            "name": "execute_command",
            "type": "cmd",
            "description": "Execute a system command",
            "command": "echo 'Command placeholder'",
            "parameters": {
                "command": {
                    "type": "str",
                    "default": None
                }
            },
            "enabled": False
        }
    }
    
    with open("rad_actions_template.json", 'w') as f:
        json.dump(template, f, indent=2)
    print("Template exported to rad_actions_template.json")

def manage_remote_hosts():
    """Manage remote machines with group organization."""
    while True:
        profile = load_profile()
        os.system('cls' if os.name == 'nt' else 'clear')
        print("╔════════════════════════════════════════╗")
        print("║   Machine & Group Management          ║")
        print(f"║   Profile: {get_profile_filename():<30}║")
        print("╚════════════════════════════════════════╝\n")
        
        # Show machines
        if profile['machines']:
            print("MACHINES:")
            for name, info in profile['machines'].items():
                status = "✓" if check_remote_health(info['ip'], info['port']) else "✗"
                group = info.get('group', 'ungrouped')
                print(f"  [{status}] {name} ({info['ip']}:{info['port']}) [Group: {group}]")
            print()
        
        # Show groups
        if profile['groups']:
            print("GROUPS:")
            for group_name, machines in profile['groups'].items():
                print(f"  • {group_name}: {', '.join(machines)}")
            print()
        else:
            print("No groups created yet.\n")
        
        print("1. Add machine")
        print("2. Remove machine")
        print("3. Create group")
        print("4. Add machine to group")
        print("5. Remove machine from group")
        print("6. Test machine connection")
        print("7. Back")
        
        choice = input("\nEnter choice (1-7): ").strip()
        
        if choice == '1':
            name = input("Machine name: ").strip()
            if name in profile['machines']:
                print("ERROR: Machine already exists!")
                time.sleep(2)
                continue
            ip = input("IP address or hostname: ").strip()
            port = input("Port (default 5555): ").strip() or "5555"
            profile['machines'][name] = {"ip": ip, "port": int(port), "group": None}
            save_profile(profile)
            print(f"Machine '{name}' added!")
            time.sleep(2)
            
        elif choice == '2':
            if profile['machines']:
                name = input("Machine name to remove: ").strip()
                if name in profile['machines']:
                    del profile['machines'][name]
                    # Remove from all groups
                    for group_machines in profile['groups'].values():
                        if name in group_machines:
                            group_machines.remove(name)
                    save_profile(profile)
                    print(f"Machine '{name}' removed!")
                    time.sleep(2)
            
        elif choice == '3':
            group_name = input("Group name: ").strip()
            if group_name in profile['groups']:
                print("ERROR: Group already exists!")
                time.sleep(2)
                continue
            profile['groups'][group_name] = []
            save_profile(profile)
            print(f"Group '{group_name}' created!")
            time.sleep(2)
            
        elif choice == '4':
            if profile['machines'] and profile['groups']:
                group = input("Group name: ").strip()
                if group not in profile['groups']:
                    print("ERROR: Group not found!")
                    time.sleep(2)
                    continue
                machine = input("Machine name: ").strip()
                if machine not in profile['machines']:
                    print("ERROR: Machine not found!")
                    time.sleep(2)
                    continue
                profile['groups'][group].append(machine)
                profile['machines'][machine]['group'] = group
                save_profile(profile)
                print(f"Machine '{machine}' added to group '{group}'!")
                time.sleep(2)
            
        elif choice == '5':
            if profile['groups']:
                group = input("Group name: ").strip()
                if group not in profile['groups']:
                    print("ERROR: Group not found!")
                    time.sleep(2)
                    continue
                machine = input("Machine name to remove: ").strip()
                if machine in profile['groups'][group]:
                    profile['groups'][group].remove(machine)
                    profile['machines'][machine]['group'] = None
                    save_profile(profile)
                    print(f"Machine '{machine}' removed from group '{group}'!")
                    time.sleep(2)
            
        elif choice == '6':
            if profile['machines']:
                name = input("Machine to test: ").strip()
                if name in profile['machines']:
                    info = profile['machines'][name]
                    if check_remote_health(info['ip'], info['port']):
                        print(f"✓ {name} is ONLINE!")
                        actions = list_remote_actions(info['ip'], info['port'])
                        if actions.get('actions'):
                            print(f"Available actions: {', '.join(actions.get('actions'))}")
                    else:
                        print(f"✗ {name} is OFFLINE!")
                    time.sleep(3)
        
        elif choice == '7':
            break


def execute_remote_action():
    """Execute action on machines: one, group, or all."""
    profile = load_profile()
    
    if not profile['machines']:
        print("No machines in profile. Add machines first!")
        time.sleep(2)
        return
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print("╔════════════════════════════════════════╗")
    print("║   Remote Action Execution             ║")
    print("╚════════════════════════════════════════╝\n")
    
    print("1. Execute on ALL machines")
    print("2. Execute on GROUP")
    print("3. Execute on ONE machine")
    
    target_choice = input("\nTarget type (1-3): ").strip()
    
    # Determine target machines
    target_machines = {}
    
    if target_choice == '1':
        target_machines = profile['machines']
        target_name = "ALL MACHINES"
        
    elif target_choice == '2':
        if not profile['groups']:
            print("ERROR: No groups available!")
            time.sleep(2)
            return
        print("\nAvailable groups:")
        for group in profile['groups'].keys():
            print(f"  • {group}")
        group = input("\nSelect group: ").strip()
        if group not in profile['groups']:
            print("ERROR: Group not found!")
            time.sleep(2)
            return
        target_machines = {m: profile['machines'][m] for m in profile['groups'][group]}
        target_name = f"GROUP: {group}"
        
    elif target_choice == '3':
        print("\nAvailable machines:")
        for machine in profile['machines'].keys():
            print(f"  • {machine}")
        machine = input("\nSelect machine: ").strip()
        if machine not in profile['machines']:
            print("ERROR: Machine not found!")
            time.sleep(2)
            return
        target_machines = {machine: profile['machines'][machine]}
        target_name = f"MACHINE: {machine}"
    
    else:
        print("ERROR: Invalid choice!")
        time.sleep(2)
        return
    
    # Check which targets are online
    online_targets = {}
    print(f"\nChecking {len(target_machines)} machine(s)...")
    for name, info in target_machines.items():
        if check_remote_health(info['ip'], info['port']):
            online_targets[name] = info
            print(f"  ✓ {name}")
        else:
            print(f"  ✗ {name} (offline)")
    
    if not online_targets:
        print("\nERROR: No online machines!")
        time.sleep(2)
        return
    
    # Select action
    print(f"\nTarget: {target_name} ({len(online_targets)} online)")
    
    info = online_targets[list(online_targets.keys())[0]]
    actions_data = list_remote_actions(info['ip'], info['port'])
    
    if not actions_data.get('actions'):
        print("ERROR: No actions available!")
        time.sleep(2)
        return
    
    print("\nAvailable actions:")
    for i, action in enumerate(actions_data.get('actions'), 1):
        print(f"{i}. {action}")
    
    action_name = input("\nSelect action: ").strip()
    if action_name not in actions_data.get('actions', []):
        print("ERROR: Action not found!")
        time.sleep(2)
        return
    
    # Execute on all online targets
    print(f"\n╔ Executing '{action_name}' on {len(online_targets)} machine(s)...\n")
    
    results = {}
    for machine_name, machine_info in online_targets.items():
        print(f"[→] {machine_name}...", end=" ", flush=True)
        result = send_remote_action(machine_info['ip'], machine_info['port'], action_name)
        results[machine_name] = result
        status = "✓" if result.get('status') == 'success' else "✗"
        print(f"{status}")
    
    # Show summary
    print(f"\n╔ EXECUTION SUMMARY\n")
    success_count = sum(1 for r in results.values() if r.get('status') == 'success')
    print(f"Success: {success_count}/{len(online_targets)}")
    
    for machine_name, result in results.items():
        status = "✓" if result.get('status') == 'success' else "✗"
        print(f"  {status} {machine_name}: {result.get('message', result.get('status'))}")
    
    time.sleep(3)

def status_dashboard():
    """Show status of all machines in profile."""
    profile = load_profile()
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("╔════════════════════════════════════════╗")
    print("║         System Status Dashboard       ║")
    print(f"║   Profile: {get_profile_filename():<27}║")
    print("╚════════════════════════════════════════╝\n")
    
    if not profile['machines']:
        print("No machines configured.")
        time.sleep(2)
        return
    
    print("CHECKING ALL MACHINES...\n")
    
    online = []
    offline = []
    
    for name, info in profile['machines'].items():
        if check_remote_health(info['ip'], info['port']):
            online.append((name, info))
        else:
            offline.append((name, info))
    
    # Online machines
    if online:
        print(f"✓ ONLINE ({len(online)}):")
        for name, info in online:
            group = info.get('group') or "ungrouped"
            actions = list_remote_actions(info['ip'], info['port'])
            action_count = len(actions.get('actions', []))
            print(f"  • {name} ({info['ip']}:{info['port']}) [Group: {group}] - {action_count} actions")
        print()
    
    # Offline machines
    if offline:
        print(f"✗ OFFLINE ({len(offline)}):")
        for name, info in offline:
            group = info.get('group') or "ungrouped"
            print(f"  • {name} ({info['ip']}:{info['port']}) [Group: {group}]")
        print()
    
    # Groups summary
    if profile['groups']:
        print("GROUPS:")
        for group_name, machines in profile['groups'].items():
            online_in_group = sum(1 for m in machines if any(o[0] == m for o in online))
            print(f"  • {group_name}: {online_in_group}/{len(machines)} online")
        print()
    
    print(f"\nTOTAL: {len(online)} online, {len(offline)} offline out of {len(profile['machines'])}")
    
    input("\nPress Enter to continue...")

def check_versions():
    """Check version status of all machines."""
    profile = load_profile()
    
    if not profile['machines']:
        print("No machines in profile.")
        time.sleep(2)
        return
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print("╔════════════════════════════════════════╗")
    print("║         Version Management            ║")
    print("╚════════════════════════════════════════╝\n")
    
    print("Checking versions on all machines...\n")
    
    machines_to_update = []
    
    for name, info in profile['machines'].items():
        if not check_remote_health(info['ip'], info['port']):
            print(f"  ✗ {name:<25} - OFFLINE")
            continue
        
        version_info = get_remote_version(info['ip'], info['port'])
        current = version_info.get('current', 'unknown')
        latest = version_info.get('latest', 'unknown')
        update_available = version_info.get('update_available', False)
        
        if update_available:
            status = f"⚠ UPDATE AVAILABLE ({current} → {latest})"
            machines_to_update.append((name, info))
        else:
            status = f"✓ Up to date ({current})"
        
        print(f"  {status:<50} {name}")
    
    if not machines_to_update:
        print("\nAll machines are up to date!")
        time.sleep(2)
        return
    
    print(f"\n{len(machines_to_update)} machine(s) need updating.")
    update = input("Update all outdated machines? (y/n): ").strip().lower()
    
    if update == 'y':
        print(f"\nTriggering updates on {len(machines_to_update)} machine(s)...\n")
        
        for name, info in machines_to_update:
            print(f"[→] {name}...", end=" ", flush=True)
            result = trigger_remote_update(info['ip'], info['port'])
            if result.get('status') in ['success', 'update_initiated']:
                print(f"✓ Update initiated (restart in {result.get('restart_in_seconds', 30)}s)")
            else:
                print(f"✗ Failed: {result.get('message')}")
        
        print(f"\nAll updates triggered! Machines will restart automatically.")
        print("Note: They'll be offline for a moment during restart.")
        time.sleep(3)

def main_menu():
    """Main menu for RAD_R_action_maker."""
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        username = getpass.getuser()
        print("╔════════════════════════════════════════╗")
        print("║    RAD_R - Multi-Machine Dispatcher   ║")
        print(f"║    Profile: {username:<29}║")
        print("╚════════════════════════════════════════╝\n")
        
        print("ACTION MANAGEMENT:")
        print("1. Create new action")
        print("2. List all actions")
        print("3. Edit action")
        print("4. Delete action")
        print("5. Export template")
        
        print("\nMACHINE MANAGEMENT:")
        print("6. Manage machines & groups")
        print("7. Status dashboard (all machines)")
        print("8. Check & update versions")
        
        print("\nREMOTE EXECUTION:")
        print("9. Execute action (to one, group, or ALL)")
        print("10. Exit")
        
        choice = input("\nEnter choice (1-10): ").strip()
        
        if choice == '1':
            create_action()
        elif choice == '2':
            list_actions()
        elif choice == '3':
            edit_action()
        elif choice == '4':
            delete_action()
        elif choice == '5':
            export_template()
        elif choice == '6':
            manage_remote_hosts()
        elif choice == '7':
            status_dashboard()
        elif choice == '8':
            check_versions()
        elif choice == '9':
            execute_remote_action()
        elif choice == '10':
            print("Goodbye!")
            sys.exit(0)
        else:
            print("ERROR: Invalid choice")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main_menu()
