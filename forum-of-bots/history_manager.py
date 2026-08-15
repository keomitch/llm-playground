# history_manager.py
import csv
import os
from datetime import datetime

HISTORY_FILE = "forum_history.csv"
MAX_MESSAGES = 200  # Keep the last 200 messages (roughly 13 full forums)

def append_message(role, content):
    """
    Append a message to the CSV history file.
    Auto-trims to keep only the last MAX_MESSAGES entries.
    """
    # Write the new message
    file_exists = os.path.isfile(HISTORY_FILE)
    
    with open(HISTORY_FILE, "a", newline='', encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        
        # Write the header if the file is new
        if not file_exists:
            writer.writerow(["timestamp", "role", "content"])
        
        writer.writerow([datetime.now().isoformat(), role, content])
    
    # Auto-trim: keep only the last MAX_MESSAGES lines
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    if len(lines) > MAX_MESSAGES + 1:  # +1 for the header row
        header = lines[0]  # Keep the header row
        keep = lines[-(MAX_MESSAGES):]  # Keep the last MAX_MESSAGES messages
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            f.write(header)
            f.writelines(keep)

def load_history():
    """
    Load all messages from the CSV file.
    Returns a list of dicts with keys: timestamp, role, content.
    """
    history = []
    if not os.path.exists(HISTORY_FILE):
        return history
    
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            history.append({
                "timestamp": row.get("timestamp", ""),
                "role": row["role"],
                "content": row["content"]
            })
    return history

def get_message_count():
    """Return the number of messages in the history file (excluding header)."""
    if not os.path.exists(HISTORY_FILE):
        return 0
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return max(0, sum(1 for _ in f) - 1)  # Subtract header row

