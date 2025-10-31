import psutil
import csv
import time
import socket
import os
import sys

# --- CONFIGURATION ---
LOG_FILE = 'lab_usage.csv'
CREDENTIALS_FILE = 'login_data.csv'  # File containing authorized user credentials
SCAN_INTERVAL = 5  # seconds

# The core feature: filtering out noisy system processes.
# We only care about applications the user actually launches.
SYSTEM_PROCESSES = [
    'system', 'smss.exe', 'csrss.exe', 'wininit.exe', 'services.exe', 'lsass.exe', 'winlogon.exe', 'explorer.exe',
    'filecoauth.exe','ctfmon.exe', 'runtimebroker.exe', 'shellexperiencehost.exe', 'searchapp.exe', 'searchui.exe', 'taskhostw.exe',
    'wmiaprvse.exe', 'msmpeng.exe', 'audiodg.exe', 'fontdrvhost.exe', 'spoolsv.exe', 'sihost.exe', 'dasghost.exe',
    'musnotifyicon.exe', 'remoteservicewindow.exe', 'backgroundtaskhost.exe', 'dwm.exe', 'conhost.exe', 'wuauclt.exe',
    'applicationframehost.exe', 'svchost.exe', 'one drive.exe', 'onedrive.exe', 'msedge.exe', 'msteams.exe',
    'skypeapp.exe', 'update.exe', 'updater.exe', 'vgc.exe', 'riotclientservices.exe', 'gamingriverservice.exe',
    'nissvc.exe', 'nvcontainer.exe', 'nvbackend.exe', 'nvidiaservers.exe', 'ccxprocess.exe',
    'adobe acrobat update service.exe', 'acrotray.exe', 'creative cloud.exe', 'google crash handler.exe',
    'googledrivefs.exe', 'discord.exe', 'steam.exe', 'epicgameslauncher.exe', 'spotify.exe', 'chrome.exe',
    'firefox.exe', 'brave.exe', 'antimalware service executable.exe', 'securityhealthservice.exe',
    'windows defender notification icon.exe', 'cmd.exe', 'powershell.exe', 'terminal.exe', 'git.exe', 'vshost.exe',
    'devenv.exe', 'wsaapp.exe', 'wservice.exe', 'officeclicktorun.exe', 'outlook.exe', 'teams.exe', 'zoom.ex'
]


# --- END CONFIGURATION ---

# --- Utility Function for Login ---

def validate_login(roll_no, name, unique_id):
    """Checks if the provided credentials match an entry in the login_data.csv file."""
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"ERROR: Credentials file '{CREDENTIALS_FILE}' not found. Cannot proceed.")
        return False

    try:
        with open(CREDENTIALS_FILE, 'r', newline='') as f:
            reader = csv.reader(f)
            next(reader)  # Skip the header row: Roll_Number,Name,Unique_ID

            for row in reader:
                # Ensure row has at least 3 columns
                if len(row) >= 3 and \
                        row[0].strip() == roll_no and \
                        row[1].strip().lower() == name.lower() and \
                        row[2].strip() == unique_id:
                    return True  # Credentials matched

            return False  # No matching credentials found

    except Exception as e:
        print(f"An error occurred reading credentials: {e}")
        return False


# 1. INITIAL SETUP
def get_user_and_pc_info():
    """Gathers mandatory identification info and handles the login process."""
    pc_name = socket.gethostname()
    user_id = 'N/A'  # Default until login succeeds

    # --- Mandatory Login Logic ---
    while True:
        print("\n--- Mandatory Login ---")
        roll_no = input("Enter your Roll Number: ")
        name = input("Enter your Full Name: ")
        unique_id = input("Enter your Unique ID: ")

        if validate_login(roll_no, name, unique_id):
            # Construct the comprehensive user_id for logging
            formatted_name = name.replace(' ', '_')
            user_id = f"{roll_no}-{formatted_name}-{unique_id}"
            print("\nLogin Successful. Starting session monitoring.")
            break
        else:
            print("\nError: Invalid credentials. Please try again.")

    # Write the header if the log file is new
    try:
        if not os.path.exists(LOG_FILE) or os.path.getsize(LOG_FILE) == 0:
            with open(LOG_FILE, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Timestamp', 'PC_Name', 'User_ID', 'Event_Type', 'Application_Name'])
    except Exception as e:
        print(f"Error during log file setup: {e}")

    # Log the Session Start immediately
    log_activity('SESSION_START', 'N/A', pc_name, user_id)
    return pc_name, user_id


def log_activity(event, app_name, pc_name, user_id):
    """Writes a timestamped log entry to the CSV file."""
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')

    # In a real project, this is where you'd use 'attrib' to secure the file.
    with open(LOG_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, pc_name, user_id, event, app_name])


# 2. THE MONITORING ENGINE
def run_logger():
    # Ensure os and sys are imported for file checks and exit


    pc_name, user_id = get_user_and_pc_info()
    print(f"\n--- Logging started for {user_id} on {pc_name} ---")
    print(f"Monitoring processes every {SCAN_INTERVAL} seconds. Press Ctrl+C to stop.")

    current_apps = set()  # Stores apps currently running

    while True:
        try:
            active_processes = set()

            # Iterate through all running processes
            for proc in psutil.process_iter(['name']):
                proc_name = proc.info['name'].lower()

                # Check 1: Is it a user application (not a system one)?
                # Check 2: Does it have an actual name?
                if proc_name and proc_name not in SYSTEM_PROCESSES:
                    active_processes.add(proc_name)

            # Detect NEW applications (APP_START)
            newly_started = active_processes - current_apps
            for app in newly_started:
                log_activity('APP_START', app, pc_name, user_id)
                print(f"-> START: {app}")

            # Detect CLOSED applications (APP_STOP)
            newly_stopped = current_apps - active_processes
            for app in newly_stopped:
                log_activity('APP_STOP', app, pc_name, user_id)
                print(f"<- STOP: {app}")

            # Update the list for the next check
            current_apps = active_processes

            time.sleep(SCAN_INTERVAL)

        except KeyboardInterrupt:
            # Log the Session Stop before exiting
            log_activity('SESSION_STOP', 'N/A', pc_name, user_id)
            print("\nSession ended. Final SESSION_STOP logged.")
            break
        except Exception as e:
            print(f"An error occurred: {e}")
            time.sleep(SCAN_INTERVAL)


if __name__ == '__main__':
    run_logger()
