import importlib
import subprocess
import os
import sys
import time
import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import urllib.request
import urllib.error

# Global module storage
MODULES = {}
SERVER_PORT = 5555
SERVER_RUNNING = False
CURRENT_VERSION = "1.0.0"
UPDATE_CHECK_INTERVAL = 3600  # Check for updates every hour
REPO_URL = "https://raw.githubusercontent.com/yourusername/mal-repo/main"  # Change this!


def check_import_modules(modules: list):
    """Import required modules and store them globally."""
    global MODULES
    for module in modules:
        try:
            MODULES[module] = importlib.import_module(module)
        except ModuleNotFoundError:
            while True:
                os.system('cls' if os.name == 'nt' else 'clear')
                ask = input(f'the module "{module}" is not installed. Do you want to download it? (Y/N) ')
                ask = ask.lower()
                if ask == 'n':
                    sys.exit(0)
                elif ask == 'y':
                    try:
                        subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', module], check=True)
                        MODULES[module] = importlib.import_module(module)
                        print(f'Successfully installed {module}')
                        time.sleep(1)
                        break
                    except subprocess.CalledProcessError:
                        print(f'ERROR: Failed to install {module}')
                        time.sleep(3)
                else:
                    print(f'ERROR: {ask} is not valid. Enter Y for yes or N for no.')
                    time.sleep(3)

check_import_modules(["mss", "requests"])
os.system('cls' if os.name == 'nt' else 'clear')

def get_latest_version():
    """Fetch latest version from repository."""
    try:
        requests = MODULES.get('requests')
        if not requests:
            return None
        response = requests.get(f"{REPO_URL}/VERSION.txt", timeout=5)
        response.raise_for_status()
        return response.text.strip()
    except Exception as e:
        print(f"[UPDATE] Failed to check version: {e}")
        return None

def check_for_updates():
    """Check if a new version is available."""
    latest = get_latest_version()
    if latest and latest != CURRENT_VERSION:
        print(f"\n[UPDATE] New version available: {latest} (current: {CURRENT_VERSION})")
        return True
    return False

def download_update():
    """Download updated MAL.py from repository."""
    try:
        requests = MODULES.get('requests')
        if not requests:
            print("[UPDATE] Cannot download: requests module not available")
            return False
        
        print("[UPDATE] Downloading new version...")
        response = requests.get(f"{REPO_URL}/MAL.py", timeout=30)
        response.raise_for_status()
        
        # Backup current version
        backup_file = f"MAL_backup_{CURRENT_VERSION}.py"
        if os.path.exists("MAL.py"):
            with open("MAL.py", 'r') as f:
                with open(backup_file, 'w') as bf:
                    bf.write(f.read())
            print(f"[UPDATE] Backup saved to {backup_file}")
        
        # Write new version
        with open("MAL.py", 'w') as f:
            f.write(response.text)
        
        print("[UPDATE] Download complete!")
        return True
    except Exception as e:
        print(f"[UPDATE] Download failed: {e}")
        return False

def restart_with_countdown(seconds=30):
    """Restart server with countdown notification."""
    global SERVER_RUNNING
    
    print(f"\n╔════════════════════════════════════════╗")
    print(f"║  Restarting in {seconds} seconds...             ║")
    print(f"║  (Updating to latest version)        ║")
    print(f"╚════════════════════════════════════════╝\n")
    
    for i in range(seconds, 0, -1):
        print(f"[RESTART] {i} seconds remaining...", end='\r')
        time.sleep(1)
    
    print("[RESTART] Server stopping... restarting with updated version")
    SERVER_RUNNING = False
    time.sleep(2)
    
    # Restart the script
    os.execv(sys.executable, [sys.executable] + sys.argv)

def auto_update_thread():
    """Background thread that checks for updates periodically."""
    while SERVER_RUNNING:
        try:
            time.sleep(UPDATE_CHECK_INTERVAL)
            if check_for_updates():
                if download_update():
                    print("\n[UPDATE] Update downloaded! Scheduling restart...")
                    time.sleep(5)
                    restart_with_countdown(30)
        except Exception as e:
            print(f"[UPDATE] Thread error: {e}")

def take_screenshots(mode):
    """
    Take a screenshot for a specific monitor mode.
    
    showcase:
        take_screenshots("1") -> scr1.png
        take_screenshots("all") -> scr1.png, scr2.png, scr3.png, scr4.png
    """
    try:
        mss = MODULES.get('mss')
        if not mss:
            print('ERROR: mss module not available')
            return
        
        if mode == "all":
            with mss.mss() as sct:
                for i in range(len(sct.monitors)):
                    scr = sct.grab(sct.monitors[i])
                    mss.tools.to_png(scr.rgb, scr.size, output=f'scr{i}.png')
                    print(f'Screenshot saved: scr{i}.png')
        elif mode in ["1", "2", "3", "4"]:
            monitor_num = int(mode)
            with mss.mss() as sct:
                if monitor_num < len(sct.monitors):
                    scr = sct.grab(sct.monitors[monitor_num])
                    mss.tools.to_png(scr.rgb, scr.size, output=f'scr{monitor_num}.png')
                    print(f'Screenshot saved: scr{monitor_num}.png')
                else:
                    print(f'ERROR: Monitor {monitor_num} not found')
        else:
            print(f'ERROR: Invalid mode "{mode}". Use "all", "1", "2", "3", or "4"')
    except Exception as e:
        print(f'ERROR in take_screenshots: {e}')

def install(A: str, filename: str | None = None):
    """
    Download and install files or Python modules.
    DO NOT USE FOR MALWARE.
    
    Usage:
        install("https://example.com/file.txt", "file.txt")  # Download file
        install("requests")  # Install module
    """
    try:
        if A.startswith("https://") or A.startswith("http://"):
            if filename is None:
                print("ERROR: filename required for URL downloads (e.g., 'file.txt')")
                return False

            requests = MODULES.get('requests')
            if not requests:
                print('ERROR: requests module not available')
                return False
            
            raw_file = requests.get(A)
            raw_file.raise_for_status()

            if filename.endswith(".exe"):
                with open(filename, "wb") as f:
                    f.write(raw_file.content)
            else:
                with open(filename, "w") as f:
                    f.write(raw_file.text)
            print(f'Successfully downloaded: {filename}')
            return True
        else:
            subprocess.run([sys.executable, '-m', 'pip', 'install', A], check=True)
            MODULES[A] = importlib.import_module(A)
            print(f'Successfully installed: {A}')
            return True
    except Exception as e:
        print(f'ERROR in install: {e}')
        return False

def load_actions():
    """Load action definitions from rad_actions.json"""
    try:
        with open('rad_actions.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("ERROR: rad_actions.json not found. Use RAD_R_action_maker.py to create actions.")
        return {}

def execute_action(action_name: str, **kwargs):
    """Execute a specific action by name."""
    actions = load_actions()
    
    if action_name not in actions:
        print(f"ERROR: Action '{action_name}' not found")
        return False
    
    action = actions[action_name]
    
    if not action.get('enabled'):
        print(f"ERROR: Action '{action_name}' is disabled")
        return False
    
    try:
        action_type = action.get('type')
        command = action.get('command')
        
        if action_type == 'function':
            # Call a local function
            if command == 'take_screenshots':
                mode = kwargs.get('mode', action.get('parameters', {}).get('mode', {}).get('default', 'all'))
                take_screenshots(mode)
                return True
            elif command == 'install':
                target = kwargs.get('target', action.get('parameters', {}).get('target', {}).get('default'))
                filename = kwargs.get('filename', action.get('parameters', {}).get('filename', {}).get('default'))
                return install(target, filename)
            else:
                print(f"ERROR: Unknown function '{command}'")
                return False
        
        elif action_type == 'cmd':
            # Execute system command
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            if result.stdout:
                print(result.stdout)
            if result.returncode != 0:
                print(f"ERROR: Command failed with code {result.returncode}")
                if result.stderr:
                    print(result.stderr)
            return result.returncode == 0
        
        elif action_type == 'script':
            # Execute Python script
            result = subprocess.run([sys.executable, command], capture_output=True, text=True)
            if result.stdout:
                print(result.stdout)
            if result.returncode != 0:
                print(f"ERROR: Script failed with code {result.returncode}")
            return result.returncode == 0
        
    except Exception as e:
        print(f"ERROR executing action '{action_name}': {e}")
        return False

def list_remote_actions():
    """List all available remote actions."""
    os.system('cls' if os.name == 'nt' else 'clear')
    actions = load_actions()
    
    if not actions:
        print("No remote actions available.")
        return
    
    print("╔════════════════════════════════════════╗")
    print("║      Available Remote Actions          ║")
    print("╚════════════════════════════════════════╝\n")
    
    for name, action in actions.items():
        status = "✓" if action.get('enabled') else "✗"
        print(f"[{status}] {name}")
        print(f"    Description: {action.get('description')}")
        print(f"    Type: {action.get('type')}")
        print()

class RemoteActionHandler(BaseHTTPRequestHandler):
    """HTTP handler for remote action requests."""
    
    def do_POST(self):
        """Handle POST requests with action data."""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            data = json.loads(body)
            
            action_name = data.get('action')
            params = data.get('params', {})
            
            print(f"\n[REMOTE] Received action: {action_name}")
            success = execute_action(action_name, **params)
            
            response = {
                'status': 'success' if success else 'failed',
                'action': action_name,
                'message': f'Action {action_name} executed'
            }
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        except Exception as e:
            error_response = {'status': 'error', 'message': str(e)}
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(error_response).encode('utf-8'))
    
    def do_GET(self):
        """Handle GET requests."""
        path = urlparse(self.path).path
        
        if path == '/list':
            actions = load_actions()
            response = {
                'status': 'success',
                'actions': list(actions.keys()),
                'count': len(actions)
            }
        elif path == '/health':
            response = {'status': 'online', 'port': SERVER_PORT, 'version': CURRENT_VERSION}
        elif path == '/version':
            latest = get_latest_version()
            response = {
                'status': 'success',
                'current': CURRENT_VERSION,
                'latest': latest,
                'update_available': latest != CURRENT_VERSION if latest else False
            }
        elif path == '/update':
            response = {
                'status': 'update_initiated',
                'message': 'Server will restart after checking and downloading update',
                'restart_in_seconds': 30
            }
            # Trigger update in background
            def trigger_update():
                time.sleep(1)
                if check_for_updates():
                    if download_update():
                        restart_with_countdown(30)
            thread = threading.Thread(target=trigger_update, daemon=True)
            thread.start()
        else:
            response = {'status': 'error', 'message': 'Unknown endpoint'}
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        return

def start_http_server():
    """Start the HTTP server for remote actions."""
    global SERVER_RUNNING
    server_address = ('0.0.0.0', SERVER_PORT)
    httpd = HTTPServer(server_address, RemoteActionHandler)
    SERVER_RUNNING = True
    
    # Start auto-update thread
    update_thread = threading.Thread(target=auto_update_thread, daemon=True)
    update_thread.start()
    
    print(f"\n╔════════════════════════════════════════╗")
    print(f"║  RAP HTTP Server Running on Port {SERVER_PORT}   ║")
    print(f"║  Version: {CURRENT_VERSION:<31}║")
    print(f"╚════════════════════════════════════════╝\n")
    print("Endpoints:")
    print(f"  POST http://localhost:{SERVER_PORT}/ - Execute action")
    print(f"  GET  http://localhost:{SERVER_PORT}/list - List actions")
    print(f"  GET  http://localhost:{SERVER_PORT}/health - Server status")
    print(f"  GET  http://localhost:{SERVER_PORT}/version - Version info")
    print(f"  GET  http://localhost:{SERVER_PORT}/update - Manual update\n")
    print("Auto-update check every hour...\n")
    print("Press Ctrl+C to stop server...\n")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nServer stopped.")
        SERVER_RUNNING = False
        httpd.server_close()

def remote_action_menu():
    """Interactive menu for remote action selection and execution."""
    while True:
        list_remote_actions()
        actions = load_actions()
        
        if not actions:
            input("Press Enter to exit...")
            break
        
        choice = input("Enter action name (or 'q' to quit): ").strip()
        
        if choice.lower() == 'q':
            break
        
        if choice in actions:
            print(f"\nExecuting '{choice}'...")
            execute_action(choice)
            input("\nPress Enter to continue...")
        else:
            print(f"ERROR: Action '{choice}' not found")
            input("Press Enter to continue...")
        
        os.system('cls' if os.name == 'nt' else 'clear')

