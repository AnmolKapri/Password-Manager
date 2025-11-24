import hashlib
import getpass
import os
from database import init_db, store_password, get_password

MASTER_FILE = "master.key"

def derive_key(master):
    # Create 32-byte AES key from master password
    return hashlib.sha256(master.encode()).digest()

# ---------------- Master Password Setup / Verification ----------------
if not os.path.exists(MASTER_FILE):
    print("⚠️ First time setup: Create a master password")
    while True:
        master = getpass.getpass("Set a master password: ")
        confirm = getpass.getpass("Confirm master password: ")
        if master == confirm:
            with open(MASTER_FILE, "w") as f:
                f.write(hashlib.sha256(master.encode()).hexdigest())
            print("✅ Master password set.\n")
            break
        else:
            print("❌ Passwords do not match. Try again.\n")
else:
    with open(MASTER_FILE) as f:
        stored_hash = f.read().strip()
    while True:
        master = getpass.getpass("Enter master password: ")
        if hashlib.sha256(master.encode()).hexdigest() == stored_hash:
            print("✅ Access granted.\n")
            break
        else:
            print("❌ Wrong password. Try again.\n")

# ---------------- Initialize Database ----------------
init_db()
key = derive_key(master)

print("🔐 Password manager ready. Type commands:")
print("Commands example:")
print('  store gmail abc@gmail.com password My Secret 123!')
print('  provide password for gmail abc@gmail.com')
print('  reset')
print('  exit\n')

# ---------------- Main Loop ----------------
while True:
    raw = input("> ").strip()       # Keep original input for passwords
    text = raw.lower()               # lowercase only for command parsing

    if text in ["exit", "quit", "close"]:
        print("🔒 Closing password manager...")
        break

    # ---------------- STORE ----------------
    if text.startswith("store"):
        try:
            # Split max 4 times to keep password intact
            parts = raw.split(maxsplit=4)
            if len(parts) < 5 or parts[3].lower() != "password":
                print("❌ Use format: store SERVICE USERNAME password PASSWORD")
                continue
            service = parts[1]
            username = parts[2]
            password = parts[4]  # keep original case + spaces
            store_password(key, service, username, password)
            print("✅ Stored successfully")
        except Exception as e:
            print("❌ Could not parse store command:", e)
        continue

    # ---------------- GET ----------------
    if "provide" in text or "password for" in text:
        try:
            # Assume format: provide password for SERVICE USERNAME
            parts = raw.split()
            service = parts[-2]
            username = parts[-1]
            pw = get_password(key, service, username)
            if pw:
                print(f"🔐 Password for {username} is: {pw}")
            else:
                print("❌ Not found")
        except Exception as e:
            print("❌ Could not parse get command:", e)
        continue

    # ---------------- RESET ----------------
    if text == "reset":
        confirm = input("⚠️ Are you sure you want to delete ALL passwords? (yes/no): ")
        if confirm.lower() == "yes":
            import sqlite3
            conn = sqlite3.connect("vault.db")
            c = conn.cursor()
            c.execute("DELETE FROM passwords")
            conn.commit()
            conn.close()
            print("✅ All passwords deleted.")
        else:
            print("❌ Reset cancelled.")
        continue

    print("❓ Unknown command")
