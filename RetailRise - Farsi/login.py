import tkinter as tk
from tkinter import messagebox
import uuid
import hashlib
import os
import sys
import ctypes
from main import AppStore

# ================== LICENSE CORE ==================

SECRET_KEY = "RetailRise_PASSWORD"

def get_hwid():
    return str(uuid.getnode())

def generate_license(hwid):
    raw = hwid + SECRET_KEY
    return hashlib.sha256(raw.encode()).hexdigest()

def check_license(key):
    return key == generate_license(get_hwid())

# ================== LICENSE FILE (HARDER TO DELETE) ==================

def license_path():
    # ذخیره در AppData (جایی که کاربر معمولاً نمی‌ره)
    base = os.getenv("APPDATA")
    folder = os.path.join(base, "RetailRise_most_securedApp")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "sys.dat")

def save_license(key):
    path = license_path()
    with open(path, "w") as f:
        f.write(key)

    # مخفی کردن فایل (ویندوز)
    try:
        ctypes.windll.kernel32.SetFileAttributesW(path, 0x02)
    except:
        pass

def load_license():
    path = license_path()
    if os.path.exists(path):
        with open(path, "r") as f:
            return f.read().strip()
    return None

# ================== MAIN APP ==================

def open_main_app():
    if __name__ == "__main__":
        AppStore().mainloop()

# ================== LICENSE WINDOW ==================

def copy_hwid():
    root.clipboard_clear()
    root.clipboard_append(hwid)
    messagebox.showinfo("کپی شد", "HWID کپی شد و آماده ارسال است")

def activate():
    user_key = entry.get().strip()

    if not user_key:
        messagebox.showwarning("خطا", "لایسنس را وارد کنید")
        return

    if check_license(user_key):
        save_license(user_key)
        messagebox.showinfo("موفق", "برنامه با موفقیت فعال شد")
        root.destroy()
        open_main_app()
    else:
        messagebox.showerror("نامعتبر", "لایسنس اشتباه است")

def open_license_window():
    global root, entry, hwid

    hwid = get_hwid()

    root = tk.Tk()
    root.title("فعال‌سازی نرم‌افزار")
    root.geometry("460x320")
    root.resizable(False, False)

    tk.Label(
        root,
        text="🔐 فعال‌سازی نرم‌افزار",
        font=("Arial", 16, "bold")
    ).pack(pady=10)

    tk.Label(root, text="شناسه سیستم (HWID):").pack()
    hwid_entry = tk.Entry(root, width=45, justify="center")
    hwid_entry.insert(0, hwid)
    hwid_entry.config(state="readonly")
    hwid_entry.pack(pady=5)

    tk.Button(
        root,
        text="📋 کپی HWID",
        command=copy_hwid
    ).pack(pady=5)

    tk.Label(root, text="License Key:").pack(pady=(15, 0))
    entry = tk.Entry(root, width=45)
    entry.pack(pady=5)

    tk.Button(
        root,
        text="فعال‌سازی",
        width=20,
        command=activate
    ).pack(pady=15)

    root.mainloop()

# ================== PROGRAM START ==================

saved_key = load_license()

if saved_key and check_license(saved_key):
    open_main_app()
else:
    open_license_window()
