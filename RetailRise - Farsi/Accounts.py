import os
import tkinter as tk
from tkinter import ttk, messagebox,simpledialog
from datetime import datetime
from pymongo import MongoClient, ASCENDING
from bson import ObjectId

# --- MongoDB setup ---
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["store"]
accounts = db["accounts"]
accounts.create_index([("created_at", ASCENDING)])


class Accounts(tk.Toplevel):
    def __init__(self,master = None):
        super().__init__(master)
        self.title("Account Management")
        self.geometry("600x500")
        self.resizable(True, True)
        self._selected_row_doc_id = None
        self._build_ui()
        self._load_accounts()

    # ---------- UI ----------
    def _build_ui(self):
        container = ttk.Frame(self, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        ttk.Label(container, text="Account Management", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 16))

        # ===== Form =====
        form_card = ttk.Frame(container, padding=16, relief="solid")
        form_card.pack(fill=tk.X)

        ttk.Label(form_card, text="Add New Account", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        # Name
        ttk.Label(form_card, text="Name").grid(row=1, column=0, sticky="w", pady=6)
        self.ent_name = ttk.Entry(form_card)
        self.ent_name.grid(row=1, column=1, sticky="ew", pady=6)

        # Phone
        ttk.Label(form_card, text="Phone").grid(row=2, column=0, sticky="w", pady=6)
        self.ent_phone = ttk.Entry(form_card)
        self.ent_phone.grid(row=2, column=1, sticky="ew", pady=6)

        # Address
        ttk.Label(form_card, text="Address").grid(row=3, column=0, sticky="w", pady=6)
        self.ent_address = ttk.Entry(form_card)
        self.ent_address.grid(row=3, column=1, sticky="ew", pady=6)

        # Debt
        ttk.Label(form_card, text="Debt").grid(row=4, column=0, sticky="w", pady=6)
        self.ent_debt = ttk.Entry(form_card)
        self.ent_debt.grid(row=4, column=1, sticky="ew", pady=6)

        form_card.columnconfigure(1, weight=1)

        # Buttons
        btns = ttk.Frame(form_card)
        btns.grid(row=5, column=0, columnspan=2, pady=(16, 0), sticky="w")

        ttk.Button(btns, text="Add", width=12, command=self._on_add).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btns, text="Delete", width=14, command=self._on_delete).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btns, text="Update", width=12, command=self._on_update).pack(side=tk.LEFT)
        ttk.Button(btns, text="🔄 Refresh", width=12, command=self._load_accounts).pack(side=tk.LEFT)
        btn = ttk.Frame(form_card)
        btn.grid(row=6, column=0, columnspan=2, pady=(16, 0), sticky="w")

        ttk.Button(btn, text="Increase", width=12, command=self._on_increase).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn, text="Decrease", width=14, command=self._on_delete).pack(side=tk.LEFT, padx=(0, 8))
        # Separator
        ttk.Separator(container).pack(fill=tk.X, pady=20)
        

        # ===== Treeview =====
        ttk.Label(container, text="Saved Accounts", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))

        list_frame = ttk.Frame(container)
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("name", "phone", "address", "debt")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=12)

        self.tree.heading("name", text="Name")
        self.tree.heading("phone", text="Phone")
        self.tree.heading("address", text="Address")
        self.tree.heading("debt", text="Debt")

        self.tree.column("name", width=120, anchor="center")
        self.tree.column("phone", width=100, anchor="center")
        self.tree.column("address", width=200, anchor="center")
        self.tree.column("debt", width=80, anchor="center")

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self._on_select_row)

        # Footer
        ttk.Label(container, text=f"MongoDB: {MONGO_URL}", foreground="#777", font=("Segoe UI", 8)).pack(anchor="w", pady=(10, 0))

    # ---------- Data ops ----------
    def _load_accounts(self):
        """Fetch docs from Mongo and display them in the treeview."""
        for i in self.tree.get_children():
            self.tree.delete(i)

        self._row_id_map = []

        try:
            docs = list(accounts.find({}, {"name": 1, "phone": 1, "address": 1, "debt": 1}).sort("created_at", ASCENDING))
            for d in docs:
                display = (d.get("name", ""), d.get("phone", ""), d.get("address", ""), d.get("debt", ""))
                self.tree.insert("", tk.END, values=display)
                self._row_id_map.append(d["_id"])
        except Exception as e:
            messagebox.showerror("Load Error", f"Could not load accounts:\n{e}")

    def _on_add(self):
        """Validate inputs and insert a new accounts."""
        name = self.ent_name.get().strip()
        phone = self.ent_phone.get().strip()
        address = self.ent_address.get().strip()
        debt_text = self.ent_debt.get().strip()


        if not name:
            messagebox.showwarning("Validation", "Name cannot be empty.")
            return
        if not debt_text or not debt_text.isdigit():
            messagebox.showwarning("Validation", "Debt must be a number.")
            return

        debt = int(debt_text)

        doc = {
            "name": name,
            "phone": phone,
            "address": address,
            "debt": debt,
            "created_at": datetime.utcnow(),
        }

        try:
            accounts.insert_one(doc)
            self._clear_form()
            self._load_accounts()
            messagebox.showinfo("Added", f"Saved accounts: {name}")
        except Exception as e:
            messagebox.showerror("Add Error", str(e))

    def _on_delete(self):
        """Delete the currently selected accounts."""
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No selection", "Select an account to delete.")
            return

        row_index = self.tree.index(sel[0])
        doc_id = self._row_id_map[row_index]

        if not messagebox.askyesno("Confirm", "Delete selected account?"):
            return

        try:
            accounts.delete_one({"_id": ObjectId(doc_id)})
            self._load_accounts()
            messagebox.showinfo("Deleted", "account deleted.")
        except Exception as e:
            messagebox.showerror("Delete Error", str(e))

    def _on_update(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning("Validation", "Select a product first")
            return

        index = self.tree.index(selected[0])
        self._selected_doc_id = self._row_id_map[index]

       


        accounts.update_one(
            {"_id": ObjectId(self._selected_doc_id)},
            {"$set": {
                "name": self.ent_name.get(),
                "phone": self.ent_phone.get(),
                "address": self.ent_address.get(),
                "debt" : int(self.ent_debt.get())
            }}
        )
        self._load_accounts()
    def _on_increase(self):
        if not self._selected_row_doc_id:
            messagebox.showwarning("Validation", "Select a product first")
            return
        

        account = accounts.find_one({"_id": ObjectId(self._selected_doc_id)})

        ask = simpledialog.askinteger(
            title="amount",
            prompt="How much you want to increase"
        )
        accounts.update_one({"_id" : ObjectId(self._selected_doc_id)}, {"$inc" : {"debt" : ask}})
        self._load_accounts()
    # ---------- Helpers ----------
    def _on_select_row(self, _evt):
        selected = self.tree.selection()
        index = self.tree.index(selected[0])
        self._selected_doc_id = self._row_id_map[index]
        account = accounts.find_one({"_id": ObjectId(self._selected_doc_id)})
        self.ent_name.delete(0, tk.END)
        self.ent_phone.delete(0, tk.END)
        self.ent_address.delete(0, tk.END)
        self.ent_debt.delete(0, account["debt"])



        self.ent_name.insert(0, account["name"])
        self.ent_phone.insert(0, account["phone"])
        self.ent_address.insert(0, account["address"])
        self.ent_debt.insert(0, account["debt"])

        

    def _clear_form(self):
        self.ent_name.delete(0, tk.END)
        self.ent_phone.delete(0, tk.END)
        self.ent_address.delete(0, tk.END)
        self.ent_debt.delete(0, tk.END)


if __name__ == "__main__":
    try:
        Accounts().mainloop()
    except Exception as e:
        messagebox.showerror(
            "Startup Error",
            f"Could not start app. Check MongoDB.\n\nDetails:\n{e}"
        )
