import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import csv
import os
import sys

# --- Configuration for Reading Logs ---
BASE_DIR = r"C:\LabLogger"
LOG_DIR = os.path.join(BASE_DIR, "logs")

# File Paths
LOG_FILE = os.path.join(LOG_DIR, "session_log.csv")
APP_LOG_FILE = os.path.join(LOG_DIR, "application_log.csv")

# SECURE ADMIN PASSWORD
ADMIN_PASSWORD = "Lab@2025"


# --- Utility Functions for File Control ---
def unlock_file(file_path):
    """Temporarily removes hidden and read-only attributes (Windows only)."""
    if os.name == 'nt' and os.path.exists(file_path):
        try:
            os.system(f'attrib -h -r "{file_path}" > nul')
        except:
            pass


def protect_file(file_path):
    """Re-applies hidden and read-only attributes (Windows only)."""
    if os.name == 'nt' and os.path.exists(file_path):
        try:
            os.system(f'attrib +h +r "{file_path}" > nul')
        except:
            pass

        # --- Viewer Core Logic ---


def view_log(log_path):
    """Unlocks, reads, and displays the content of a specified CSV log file."""

    if not os.path.exists(LOG_DIR):
        messagebox.showerror("Error", f"Log directory not found: {LOG_DIR}. Check network path.")
        return

    unlock_file(log_path)

    data = []
    try:
        with open(log_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            data = list(reader)

    except FileNotFoundError:
        messagebox.showerror("Error", "Log file not found in the configured path.")
        return
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read log: {e}")
        return
    finally:
        protect_file(log_path)

    if not data or len(data) == 1 and not data[0]:
        messagebox.showinfo("Log Empty", "The log file contains no records yet.")
        return

    # Display the data in a new Tkinter Toplevel window
    display_data_window = tk.Toplevel(root)
    display_data_window.title(f"Log Viewer: {os.path.basename(log_path)}")
    display_data_window.geometry("1000x600")

    header = data[0]
    content = data[1:]

    # Setup Treeview (table widget) for display
    tree_frame = tk.Frame(display_data_window)
    tree_frame.pack(pady=10, padx=10, fill='both', expand=True)

    tree_scroll_y = tk.Scrollbar(tree_frame, orient="vertical")
    tree_scroll_y.pack(side="right", fill="y")
    tree_scroll_x = tk.Scrollbar(tree_frame, orient="horizontal")
    tree_scroll_x.pack(side="bottom", fill="x")

    tree = ttk.Treeview(tree_frame,
                        columns=header,
                        show="headings",
                        yscrollcommand=tree_scroll_y.set,
                        xscrollcommand=tree_scroll_x.set)
    tree.pack(fill='both', expand=True)

    tree_scroll_y.config(command=tree.yview)
    tree_scroll_x.config(command=tree.xview)

    for col in header:
        tree.heading(col, text=col, anchor="w")
        tree.column(col, anchor="w", width=120)

    for row in content:
        padded_row = row + [''] * (len(header) - len(row))
        tree.insert('', tk.END, values=padded_row)

    tree.column("#1", width=150)


def authenticate_and_view(log_choice):
    password = simpledialog.askstring("Admin Login", "Enter Admin Password:", show='*')

    if password == ADMIN_PASSWORD:
        if log_choice == "session":
            view_log(LOG_FILE)
        elif log_choice == "apps":
            view_log(APP_LOG_FILE)
    else:
        messagebox.showerror("Authentication Failed", "Incorrect password. Access Denied.")


# --- Main Instructor UI ---
root = tk.Tk()
root.title("Instructor Log Viewer 📚")
root.geometry("450x250")
root.resizable(False, False)

style = ttk.Style()
style.theme_use('clam')

tk.Label(root, text="Admin Log Access Portal", font=("Arial", 18, "bold"), fg="#003366").pack(pady=15)
tk.Label(root, text="Please select the log file to view:").pack()

button_frame = tk.Frame(root)
button_frame.pack(pady=15, padx=20)

ttk.Button(button_frame,
           text="View Session Log (Login/Events)",
           command=lambda: authenticate_and_view("session")).pack(fill='x', pady=5)

ttk.Button(button_frame,
           text="View Application Log (Usage)",
           command=lambda: authenticate_and_view("apps")).pack(fill='x', pady=5)

root.mainloop()