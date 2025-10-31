import csv
import os

LOG_FILE = 'lab_usage.csv'
ADMIN_PASSWORD = 'Lab@2025'  # Hardcoded for this simple example


def display_logs():
    """Reads the log file and displays its contents in a clear table."""
    print("--- COLLEGE LAB USAGE LOG VIEWER ---")

    # Simple Admin Authentication Check
    password = input("Enter Admin Password: ")
    if password != ADMIN_PASSWORD:
        print("Access Denied. Incorrect password.")
        return

    try:
        # Check if the log file exists before trying to open it
        if not os.path.exists(LOG_FILE):
            print(f"\nLog file '{LOG_FILE}' not found. No data recorded yet.")
            return

        with open(LOG_FILE, mode='r', newline='') as f:
            reader = csv.reader(f)
            header = next(reader)  # Read the header row

            # Calculate column widths for neat display
            col_widths = [len(col) for col in header]
            data_rows = list(reader)

            # Determine max width needed for each column based on content
            for row in data_rows:
                for i, cell in enumerate(row):
                    if len(cell) > col_widths[i]:
                        col_widths[i] = len(cell)

            # Add a bit of padding (e.g., 2 spaces)
            col_widths = [w + 2 for w in col_widths]

            # Print Header
            header_line = "".join(f"{h.ljust(col_widths[i])}" for i, h in enumerate(header))
            print("\n" + "=" * len(header_line))
            print(header_line)
            print("=" * len(header_line))

            # Print Data Rows
            for row in data_rows:
                row_line = "".join(f"{r.ljust(col_widths[i])}" for i, r in enumerate(row))
                print(row_line)

            print("-" * len(header_line))
            print(f"\nTotal Log Entries: {len(data_rows)}")

    except Exception as e:
        print(f"\nError reading log file: {e}")


if __name__ == '__main__':
    display_logs()
