import tkinter as tk
from tkinter import messagebox
import os
import csv
import platform
import socket
import getpass
from datetime import datetime
import threading
import psutil
import time
import sys
import ctypes # For Windows idle time calculation

# --- Configuration & Setup ---
BASE_DIR = r"C:\LabLogger"
LOG_DIR = os.path.join(BASE_DIR, "logs")

# File Paths
STUDENT_FILE = os.path.join(LOG_DIR, "authorized_students.csv")
LOG_FILE = os.path.join(LOG_DIR, "session_log.csv")
APP_LOG_FILE = os.path.join(LOG_DIR, "application_log.csv")

# Create folders if missing
os.makedirs(LOG_DIR, exist_ok=True)

# --- File Protection Functions (Windows Specific) ---
def protect_file(file_path):
    """Make file hidden and read-only (Windows only)."""
    if os.name == 'nt' and os.path.exists(file_path):
        try:
            os.system(f'attrib +h +r "{file_path}" > nul')
        except:
            pass

def unlock_file(file_path):
    """Remove hidden & read-only attributes before writing (Windows only)."""
    if os.name == 'nt' and os.path.exists(file_path):
        try:
            os.system(f'attrib -h -r "{file_path}" > nul')
        except:
            pass

        # --- LOG CLEARING UTILITY FUNCTION ---
def clear_log_files():
    """Clears all data from the main log files and re-protects them."""

    files_to_clear = [LOG_FILE, APP_LOG_FILE]

    for file_path in files_to_clear:
        if os.path.exists(file_path):
            try:
                unlock_file(file_path)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.truncate(0)
            except Exception:
                pass
# --------------------------------------

# --- Create student list if missing ---
if not os.path.exists(STUDENT_FILE):
    try:
        with open(STUDENT_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Roll_No", "Name"])
            writer.writerows([
                ["1001", "Amit Patil"],
                ["1002", "Sneha Joshi"],
                ["1003", "Rohan Deshmukh"],
                ["2023", "Sanskar Rangole"]
            ])
        protect_file(STUDENT_FILE)
    except Exception:
        pass

# --- Read valid students ---
def load_students():
    unlock_file(STUDENT_FILE)
    valid = {}
    try:
        with open(STUDENT_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                valid[row["Roll_No"].strip()] = row["Name"].strip().lower()
    except Exception:
        valid = {}
    protect_file(STUDENT_FILE)
    return valid

# --- Logging Functions ---
def log_usage(roll, name, event_type="LOGIN", details="N/A"):
    """Logs session data and custom events to the main session log."""
    unlock_file(LOG_FILE)
    now = datetime.now().strftime("%Y-%m-%d, %H:%M:%S")
    pc_name = platform.node()
    system_user = getpass.getuser()
    try:
        ip_addr = socket.gethostbyname(socket.gethostname())
    except:
        ip_addr = "N/A"

    data = [now, pc_name, system_user, ip_addr, roll, name, event_type, details]

    file_exists_and_not_empty = os.path.exists(LOG_FILE) and os.stat(LOG_FILE).st_size > 0

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists_and_not_empty:
            writer.writerow(["DateTime", "PC_Name", "System_User", "IP_Address", "Roll_No", "Name", "Event_Type", "Details"])
        writer.writerow(data)

    protect_file(LOG_FILE)

# --- Background Monitoring Functions ---
def get_idle_time():
    """Gets the system idle time in seconds (Windows only)."""
    if os.name != 'nt':
        return 0
    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]
    try:
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
        millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
        return millis / 1000  # seconds
    except:
        return 0

def monitor_apps(roll, name):
    """
    FIXED: Monitors running user applications with a 5-second check frequency
    and aggressive process name exclusion list to ensure clean logging.
    """
    logged_processes = set()

    # FINAL, EXTENSIVE LIST OF COMMON WINDOWS & BACKGROUND PROCESSES TO IGNORE (in lowercase)
    SYSTEM_PROCESSES_TO_IGNORE = {
        # Core Windows and System Services
        'svchost.exe', 'lsass.exe', 'services.exe', 'wininit.exe', 'system',
        'smss.exe', 'csrss.exe', 'explorer.exe', 'taskmgr.exe', 'runtimebroker.exe',
        'dwm.exe', 'ctfmon.exe', 'conhost.exe', 'securityhealthservice.exe',
        'audiodg.exe', 'wmiadap.exe', 'wermgr.exe', 'mscorsvw.exe', 'py.exe',
        'pythonw.exe', 'python.exe', 'pro.exe', # Ignore Python/Logger processes

        # Non-Essential Windows/Microsoft/Vendor Background Tasks (FROM YOUR LOGS)
        'castsrv.exe', 'dllhost.exe', 'locationnotificationwindows.exe',
        'textinputhost.exe', 'shellexperiencehost.exe', 'securityhealthsy.exe',
        'filecoauth.exe', 'messagingplugin.exe', 'systemnotificationplugin.exe',
        'locator.exe', 'systemsettingsbroker.exe', 'browserhost.exe',
        'mc-extn-browserhost.exe', 'lenovovantage-vantagecoreaddin.exe',
        'msedge.exe', 'fsnotifier.exe', 'smartscreeen.exe', 'aggregatorhost.exe',
        'mononotificationux.exe', 'systemsettings.exe', 'winstore.app.exe',
        'searchapp.exe', 'searchui.exe', 'microsoft.photos.exe',
        'reminderserver.exe', 'msftte.exe', 'sihost.exe', 'applicationframehost.exe',
        'settingsthresholdserver.exe', 'backgroundtaskhost.exe', 'startmenuexperiencehost.exe',
        'lockapp.exe', 'microsoftedgeupdate.exe', 'microsoftedgesh.exe', 'mshta.exe',
        'systemeventsbrokerserver.exe', 'usocoreworker.exe', 'windows.internal.shell.applauncher.exe',
        'winnode.exe', 'wwahost.exe', 'yourphone.exe', 'taskhostw.exe',
        'cmd.exe', 'powershell.exe', 'onedrive.exe', 'dropbox.exe',
        'microsoft.wallet.exe', 'smartscreen.exe', 'vcruntime140.dll', 'vcruntime140_1.dll',
        # Additional processes seen in second screenshot:
        'mmc-fw-host.exe', 'gamingriverservice.exe', 'mpbendpointservice.exe',
        'mononotificationservice.exe', 'monoservice4.exe', 'uiautomationcore.exe',
        'widgetshost.exe', 'winthk.exe', 'wobservice.exe', 'winlogon.exe',
        'ffhotkeyutility.exe', 'wmiprvse.exe', 'avz.exe', 'mcafeeutility.exe',
        'unisccapp.exe', 'nisdrv.exe', 'automodedetect.exe', 'uithk.exe',
        'ffhotkeycapillumain.exe', 'searchindexer.exe', 'lenovomoderncontrollerplugindevice.exe',
        'searchhost.exe', 'widgets.exe', 'userdatainbroker.exe',
        'lenovovantage-uacprompt.exe', 'widgets.exe', 'mc-sysmon.exe',
        'mononotificationux.exe', 'vmsapi.exe', 'lenovovantage-(vantagecoreaddin).exe',
        'phoneserviceshost.exe', 'securityhealthsystray.exe', 'wmplayer.exe',
        'node.exe', 'autoupc.exe', 'ctaudiosrv.exe', 'igfxpers.exe', 'igfxtray.exe',
        'nvtray.exe', 'realservice.exe', 'realsched.exe', 'rtwlanex.exe',
        'tabtip.exe', 'samsungupdate.exe', 'ssu.exe'
    }

    # Ensure header is present in the app log file
    file_exists_and_not_empty = os.path.exists(APP_LOG_FILE) and os.stat(APP_LOG_FILE).st_size > 0
    if not file_exists_and_not_empty:
        unlock_file(APP_LOG_FILE)
        with open(APP_LOG_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["DateTime", "Roll_No", "Name", "Process_Name"])
        protect_file(APP_LOG_FILE)

    while True:
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            data_to_write = []

            for proc in psutil.process_iter():

                proc_name = 'N/A'

                try:
                    proc_name = proc.name().lower()

                    if not proc_name:
                        continue

                    # Log only if it is NOT a known system process
                    if proc_name not in SYSTEM_PROCESSES_TO_IGNORE:
                        if proc_name not in logged_processes:

                            # EXCLUSION CHECK for specific process names that are child-processes but not main apps
                            if proc_name in ['iexplore.exe', 'chrome.exe', 'firefox.exe', 'pycharm64.exe', 'notepad.exe', 'code.exe', 'whatsapp.exe', 'zoom.exe', 'spotify.exe']:
                                # These are definitely user apps, so log them.
                                pass
                            elif 'host' in proc_name or 'service' in proc_name or 'agent' in proc_name or 'broker' in proc_name:
                                # Skip anything containing common background service terms
                                continue

                            data_to_write.append([now, roll, name, proc_name])
                            logged_processes.add(proc_name)

                except (psutil.NoSuchProcess, psutil.AccessDenied, Exception):
                    continue

            if data_to_write:
                unlock_file(APP_LOG_FILE)
                with open(APP_LOG_FILE, "a", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerows(data_to_write)
                protect_file(APP_LOG_FILE)

            time.sleep(5) # Check every 5 seconds (FIXED FREQUENCY)

        except Exception as e:
            time.sleep(5) # Sleep before retry

def monitor_idle_time(roll, name):
    """Checks for user inactivity and logs an event."""
    IDLE_TIMEOUT = 300  # 5 minutes
    WARNING_TIME = IDLE_TIMEOUT - 60

    while True:
        try:
            if os.name != 'nt':
                time.sleep(300)
                continue

            idle_seconds = get_idle_time()

            if idle_seconds > WARNING_TIME and idle_seconds < IDLE_TIMEOUT:
                root.after(0, lambda: messagebox.showwarning("Inactivity Warning",
                                                             "PC is idle. Please resume work. Session will be logged as inactive in 60 seconds."))

            if idle_seconds > IDLE_TIMEOUT:
                log_usage(roll, name, "IDLE_SESSION_LOGGED", f"{int(idle_seconds)}s idle time.")
                break

            time.sleep(30)

        except Exception:
            time.sleep(30)


# --- GUI Logic ---
def disable_close():
    messagebox.showwarning("Action Blocked", "You must enter your details before closing.")

def show_confirmation():
    for widget in frame.winfo_children():
        widget.destroy()
    tk.Label(frame, text="✅ Thank You!", font=("Arial", 28, "bold"), bg="white", fg="green").pack(pady=20)
    tk.Label(frame, text="Monitoring is active.", font=("Arial", 16), bg="white").pack(pady=10)

    root.withdraw()

def submit():
    roll = entry_roll.get().strip()
    name = entry_name.get().strip()

    if not roll or not name:
        messagebox.showerror("Error", "Both Roll Number and Name are required.")
        return
    if not roll.isdigit():
        messagebox.showerror("Error", "Roll number must be numeric.")
        return

    valid_students = load_students()

    if roll not in valid_students or valid_students[roll] != name.lower():
        log_usage(roll, name, "ATTEMPT_FAIL", "Invalid Roll/Name combination.")
        messagebox.showerror("Access Denied", "Invalid roll number or name.")
        return

    try:
        log_usage(roll, name)

        threading.Thread(target=monitor_apps, args=(roll, name), daemon=True).start()
        threading.Thread(target=monitor_idle_time, args=(roll, name), daemon=True).start()

        show_confirmation()

    except Exception as e:
        log_usage(roll, name, "CRITICAL_ERROR", f"Login/Setup failed: {e}")
        messagebox.showerror("System Error", f"A critical error occurred. Error: {e}")

# --- EXECUTION START ---
clear_log_files()

# --- Tkinter UI Setup ---
root = tk.Tk()
root.title("College Lab PC Usage Logger")
root.attributes('-fullscreen', True)
root.configure(bg="#E6F0FA")
root.protocol("WM_DELETE_WINDOW", disable_close)
root.bind("<Alt-F4>", lambda e: "break")
root.bind('<Return>', lambda event: submit())

frame = tk.Frame(root, bg="white", padx=40, pady=30, highlightbackground="black", highlightthickness=2)
frame.place(relx=0.5, rely=0.5, anchor="center")

tk.Label(frame, text="🖥️  College Lab PC Logger", font=("Arial", 26, "bold"), bg="white", fg="#003366").grid(
    row=0, column=0, columnspan=2, pady=(10, 20))

tk.Label(frame, text="Roll Number:", font=("Arial", 16), bg="white").grid(row=1, column=0, sticky="e", padx=10, pady=10)
entry_roll = tk.Entry(frame, font=("Arial", 16), width=20)
entry_roll.grid(row=1, column=1, padx=10, pady=10)
entry_roll.focus_set()

tk.Label(frame, text="Name:", font=("Arial", 16), bg="white").grid(row=2, column=0, sticky="e", padx=10, pady=10)
entry_name = tk.Entry(frame, font=("Arial", 16), width=20)
entry_name.grid(row=2, column=1, padx=10, pady=10)

tk.Button(frame, text="Submit (Press Enter)", font=("Arial", 16, "bold"), bg="#007B55", fg="white", command=submit).grid(
    row=3, column=0, columnspan=2, pady=20)

tk.Label(frame, text="© Department of CSBS", font=("Arial", 10), bg="white", fg="gray").grid(
    row=4, column=0, columnspan=2, pady=(10, 0))

root.mainloop()