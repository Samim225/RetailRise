import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pymongo import MongoClient, ASCENDING
import os
from bson import ObjectId
from Admin import Admin
from Accounts import Accounts
from status import Status
from datetime import datetime
from Return import Return
from Added_Items_list import Items_list
from PIL import Image, ImageTk
# ===== DATABASE (UNCHANGED) =====
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")

client = MongoClient(MONGO_URL)
db = client["store"]
col = db["selling"]
status = db["status"]
Sell_Menu = db["Sell_Menu"]

col.create_index([("created_at", ASCENDING)])


class AppStore(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("🛒 RetailRise - مدیریت فروشگاه")
        self.geometry("1100x650")
        self.resizable(True, True)

        self.password = "Samim"
        self._row_id_map = []
        self._selected_doc_id = None
        self.admin = None
        self.status = None
        self.accounts = None
        self.return_items = None
        self.items_list = None




        # Set colors
        self.primary_color = "#1164b8"
        self.secondary_color = "#3498db"
        self.accent_color = "#e74c3c"
        self.success_color = "#27ae60"
        self.bg_color = "#f8f9fa"
        
        # Configure window
        self.configure(background=self.bg_color)
       
        self._build_ui()
        self._load_stocks()
        self._auto_refresh()

    # ================= UI STRUCTURE =================
    def _build_ui(self):
        self._create_menu()
        self._header()
        self._main_content()
        self._footer()

    # ================= HEADER =================
    def _header(self):
        # Load logo image
        

        header = tk.Frame(self, bg=self.primary_color, height=120)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        # Logo and title section
        title_frame = tk.Frame(header, bg=self.primary_color)
        title_frame.pack(expand=True, fill="both", padx=30, pady=20)
        
        # Logo

        
        # Title text
        title_text = tk.Label(
            title_frame,
            text="RetailRise",
            font=("Segoe UI", 28, "bold"),
            bg=self.primary_color,
            fg="white"
        )
        title_text.pack(side="left")
        
        subtitle = tk.Label(
            title_frame,
            text="مدیریت فروشگاه",
            font=("Segoe UI", 12),
            bg=self.primary_color,
            fg="#ecf0f1"
        )
        subtitle.pack(side="left", padx=(10, 0))
        
        # Quick stats on right
        stats_frame = tk.Frame(header, bg=self.primary_color)
        stats_frame.pack(side="right", padx=30, pady=20)
        
        # Quick stat items
        stats = [
            ("📦 Products", "24"),
            ("💰 Today's Sales", "$1,234"),
            ("⚡ Active", "18"),
            ("📈 Growth", "+12%")
        ]
        
        for i, (label, value) in enumerate(stats):
            stat_frame = tk.Frame(stats_frame, bg=self.primary_color)
            stat_frame.pack(side="left", padx=15)
            
            tk.Label(
                stat_frame,
                text=value,
                font=("Segoe UI", 14, "bold"),
                bg=self.primary_color,
                fg="white"
            ).pack()
            
            tk.Label(
                stat_frame,
                text=label,
                font=("Segoe UI", 9),
                bg=self.primary_color,
                fg="#bdc3c7"
            ).pack()

    # ================= MAIN CONTENT =================
    def _main_content(self):
        main_container = tk.Frame(self, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Two column layout
        main_container.columnconfigure(0, weight=1, minsize=350)
        main_container.columnconfigure(1, weight=3)
        main_container.rowconfigure(0, weight=1)
        
        # Left Panel - Actions
        self._left_panel(main_container)
        
        # Right Panel - Products
        self._right_panel(main_container)

    # ================= LEFT PANEL =================
    def _left_panel(self, parent):
        left_container = tk.Frame(parent, bg="white", relief="solid", borderwidth=1)
        left_container.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        # Panel header
        header_frame = tk.Frame(left_container, bg="#f1f1f1", height=50)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="⚡ فروش سریع",
            font=("Segoe UI", 12, "bold"),
            bg="#f1f1f1",
            fg=self.primary_color
        ).pack(side="left", padx=20, pady=15)
        
        # Content area
        content_frame = tk.Frame(left_container, bg="white")
        content_frame.pack(fill="both", expand=True, padx=25, pady=20)
        
        # Search section
        tk.Label(
            content_frame,
            text="🔍 جستجوی محصول",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg=self.secondary_color
        ).pack(anchor="w", pady=(0, 10))
        
        search_frame = tk.Frame(content_frame, bg="white")
        search_frame.pack(fill="x", pady=(0, 20))
        
        self.ent_name = ttk.Entry(
            search_frame,
            font=("Segoe UI", 11),
            width=25
        )
        self.ent_name.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        search_btn = tk.Button(
            search_frame,
            text="جستجو",
            command=self.search,
            bg=self.secondary_color,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            cursor="hand2"
        )
        search_btn.pack(side="right")
        
        # Divider
        tk.Frame(content_frame, height=1, bg="#e0e0e0").pack(fill="x", pady=20)
        
        # Action buttons section
        tk.Label(
            content_frame,
            text="📋 Product Actions",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2c3e50"
        ).pack(anchor="w", pady=(0, 15))
        
        actions = [
            ("➕ اضافه به سبد", self._buy_product, self.success_color),
            ("📋 سبد خرید", self._open_items_list, "#9b59b6"),
            ("📊 آمار", self._open_status, "#3498db"),
        ]
        
        for text, command, color in actions:
            btn = tk.Button(
                content_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Segoe UI", 10),
                relief="flat",
                height=2,
                cursor="hand2",
                anchor="w",
                padx=20
            )
            btn.pack(fill="x", pady=5)
            
            # Add hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=self._darken_color(b.cget("bg"))))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.configure(bg=c))

    def _darken_color(self, color):
        """Helper to darken a hex color"""
        if color.startswith('#'):
            rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            darkened = tuple(max(0, c - 30) for c in rgb)
            return f'#{darkened[0]:02x}{darkened[1]:02x}{darkened[2]:02x}'
        return color

    # ================= RIGHT PANEL =================
    def _right_panel(self, parent):
        right_container = tk.Frame(parent, bg="white", relief="solid", borderwidth=1)
        right_container.grid(row=0, column=1, sticky="nsew")
        
        # Panel header
        header_frame = tk.Frame(right_container, bg="#f1f1f1", height=50)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="📦 محصولات",
            font=("Segoe UI", 12, "bold"),
            bg="#f1f1f1",
            fg=self.primary_color
        ).pack(side="left", padx=20, pady=15)
        
        # Filter buttons
        filter_frame = tk.Frame(header_frame, bg="#f1f1f1")
        filter_frame.pack(side="right", padx=20)
        
       
        
        # Treeview container
        tree_frame = tk.Frame(right_container, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Create Treeview with custom style
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure("Custom.Treeview",
            background="white",
            foreground="black",
            rowheight=30,
            fieldbackground="white",
            bordercolor="#e0e0e0",
            borderwidth=0
        )
        style.configure("Custom.Treeview.Heading",
            background="#f8f9fa",
            foreground=self.primary_color,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padding=10
        )
        
        columns = ("name", "stock", "price", "status")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15,
            style="Custom.Treeview"
        )
        
        # Configure headings
        self.tree.heading("name", text="نام محصول")
        self.tree.heading("stock", text="مقدار", anchor="center")
        self.tree.heading("price", text="قیمت ($)", anchor="center")

        
        # Configure columns
        self.tree.column("name", width=300, minwidth=200)
        self.tree.column("stock", width=100, minwidth=80, anchor="center")
        self.tree.column("price", width=120, minwidth=100, anchor="center")
        self.tree.column("status", width=120, minwidth=100, anchor="center")
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

    # ================= FOOTER =================
    def _footer(self):
        footer = tk.Frame(self, bg="#ecf0f1", height=60)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        
        # Left side - Date and info
        left_footer = tk.Frame(footer, bg="#ecf0f1")
        left_footer.pack(side="left", padx=30, fill="y")
        
        date_text = datetime.now().strftime("%A, %B %d, %Y")
        tk.Label(
            left_footer,
            text=f"📅 {date_text}",
            font=("Segoe UI", 10),
            bg="#ecf0f1",
            fg="#7f8c8d"
        ).pack(side="left", padx=5)
        
        tk.Label(
            left_footer,
            text="•",
            font=("Segoe UI", 10),
            bg="#ecf0f1",
            fg="#7f8c8d"
        ).pack(side="left", padx=10)
        
        tk.Label(
            left_footer,
            text="🟢 وصل شد",
            font=("Segoe UI", 10),
            bg="#ecf0f1",
            fg="#27ae60"
        ).pack(side="left", padx=5)
        
        # Right side - Buttons
        right_footer = tk.Frame(footer, bg="#ecf0f1")
        right_footer.pack(side="right", padx=30, fill="y")
        
        # Refresh button with icon
        refresh_btn = tk.Button(
            right_footer,
            text="🔄 Refresh",
            command=self._refresh,
            bg="white",
            fg=self.primary_color,
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            borderwidth=1,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        refresh_btn.pack(side="right", padx=5)
        
        # Export button
        export_btn = tk.Button(
            right_footer,
            text="📤 Export",
            bg="white",
            fg=self.primary_color,
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            borderwidth=1,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        export_btn.pack(side="right", padx=5)
        
        # Settings button
        settings_btn = tk.Button(
            right_footer,
            text="⚙️ تنظیمات",
            bg="white",
            fg=self.primary_color,
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            borderwidth=1,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        settings_btn.pack(side="right", padx=5)

    # ================= CREATE MENU =================
    def _create_menu(self):
        menubar = tk.Menu(self, bg=self.primary_color, fg="white", font=("Segoe UI", 10))
        self.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg="white", fg="black", font=("Segoe UI", 10))
        menubar.add_cascade(label="📁 File", menu=file_menu)
        
        file_menu.add_command(label="👨‍💼 صفحه ادمین", command=self._open_admin)
        file_menu.add_command(label="📊 آمار", command=self._open_status)
        file_menu.add_command(label="👥 حساب ها", command=self._open_accounts)
        file_menu.add_separator()
        file_menu.add_command(label="🔄️ برگشت", command=self._open_return)
        file_menu.add_separator()
        file_menu.add_command(label="🚪 خروج", command=self.quit)
        

       
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0, bg="white", fg="black", font=("Segoe UI", 10))
        menubar.add_cascade(label="👁️ دید", menu=view_menu)
        view_menu.add_command(label="تازه سازی", command=self._refresh)
      
        
       
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg="white", fg="black", font=("Segoe UI", 10))
        menubar.add_cascade(label="❓ کمک", menu=help_menu)

    
    # ================= DATA (Receive from DB) =================
    def _load_stocks(self):
        # ... (keep your original _load_stocks method exactly as is)
        self.tree.delete(*self.tree.get_children())
        self._row_id_map.clear()

        for d in col.find({"stocks": {"$gt": 0}}).sort("created_at", ASCENDING):
            self.tree.insert(
                "",
                tk.END,
                values=(d["name"], d["stocks"], f"${d['price']}")
            )
            self._row_id_map.append(d["_id"])

    # ================= ACTIONS =================
    def _buy_product(self):
        # ... (keep your original _buy_product method exactly as is)
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Validation", "لطفا یک محصول را انتخاب کنید")
            return

        index = self.tree.index(selected[0])
        self._selected_doc_id = self._row_id_map[index]
       
        Product = col.find_one({"_id": ObjectId(self._selected_doc_id)})
     
        if Product["KG"] == False:
           
            ask = simpledialog.askinteger(
            title="How many",
            prompt="چند دانه میخواهید بفروشید"
            )
            if not ask:
                return

            elif ask > Product["stocks"]:
             messagebox.showerror("Not Valid", "موجودی کافی نیست")
             self._load_stocks()
             return

            else:
              result = ask * Product["price"]
              profit = ask * Product["profit_from"]
              if_exist = Sell_Menu.find_one({"_id": ObjectId(self._selected_doc_id)})



            if if_exist == None:
             
                Sell_Menu.insert_one(
                {"_id": ObjectId(self._selected_doc_id), "name": Product["name"],"stock" : ask, "total" : result,"profit" : profit}
                )
            elif self._selected_doc_id == if_exist["_id"]:
               
                Sell_Menu.update_one({"_id": ObjectId(self._selected_doc_id)},
                 {"$inc": {"stock": ask}, }, upsert= True
                )
                Sell_Menu.update_one({"_id": ObjectId(self._selected_doc_id)},
                 {"$inc": {"total": result}, }, upsert= True
                )
                Sell_Menu.update_one({"_id": ObjectId(self._selected_doc_id)},
                 {"$inc": {"profit": profit}, }, upsert= True
                )   
             
            else:
                return
        else:
            asks = simpledialog.askfloat(
            title="How much",
            prompt="چند گرم/کیلو"
            )
            if not asks:
             return

            elif asks > Product["stocks"]:
             messagebox.showerror("Not Valid", "موجودی کافی نیست")
             self._load_stocks()
             return

            else:
             result = asks * Product["price"]
             profit = asks * Product["profit_from"]
             if_exist = Sell_Menu.find_one({"_id": ObjectId(self._selected_doc_id)})
             result =asks * Product["price"]
             profit = asks * Product["profit_from"]

        
            if_exist = Sell_Menu.find_one({"_id": ObjectId(self._selected_doc_id)})
            if if_exist == None:
             
                Sell_Menu.insert_one(
                {"_id": ObjectId(self._selected_doc_id), "name": Product["name"],"stock" : asks, "total" : result,"profit" : profit}
                )
 
            elif self._selected_doc_id == if_exist["_id"]:
               
                Sell_Menu.update_one({"_id": ObjectId(self._selected_doc_id)},
                 {"$inc": {"stock": asks}, }, upsert= True
                )
                Sell_Menu.update_one({"_id": ObjectId(self._selected_doc_id)},
                 {"$inc": {"total": result}, }, upsert= True
                )
                Sell_Menu.update_one({"_id": ObjectId(self._selected_doc_id)},
                 {"$inc": {"profit": profit}, }, upsert= True)
                
            else:
                return


                
        self._load_stocks()

    def search(self):
        # ... (keep your original search method exactly as is)
        query = self.ent_name.get().strip()

        self.tree.delete(*self.tree.get_children())
        self._row_id_map.clear()

        if query:
            results = col.find({"name": {"$regex": query, "$options": "i"}})
        else:
            results = col.find({"stocks": {"$gt": 0}})

        for d in results:
            self.tree.insert(
                "",
                tk.END,
                values=(d["name"], d["stocks"], f"${d['price']}")
            )
            self._row_id_map.append(d["_id"])

    def _open_items_list(self):
        # ... (keep your original _open_admin method exactly as is)
        if self.items_list is not None and self.items_list.winfo_exists():
            self.items_list.lift()        
            self.items_list.focus_force()   
            return
        self.items_list = Items_list(self)
        self.items_list.protocol("WM_DELETE_WINDOW", self._on_items_list_close)
    def _on_items_list_close(self):

        self.items_list.destroy()
        self.items_list = None

    def _open_admin(self):
        # ... (keep your original _open_admin method exactly as is)
        if self.admin is not None and self.admin.winfo_exists():
            self.admin.lift()        
            self.admin.focus_force()   
            return
        self.admin = Admin(self)
        self.admin.protocol("WM_DELETE_WINDOW", self._on_admin_close)
    def _on_admin_close(self):

        self.admin.destroy()
        self.admin = None
        
    def _open_status(self):
        # ... (keep your original _open_admin method exactly as is)
        if self.status is not None and self.status.winfo_exists():
            self.status.lift()        
            self.status.focus_force()   
            return

        self.status = Status(self)
        self.status.protocol("WM_DELETE_WINDOW", self._on_status_close)
    def _on_status_close(self):
        self.status.destroy()
        self.status = None
        
    def _open_accounts(self):
        # ... (keep your original _open_admin method exactly as is)
        if self.accounts is not None and self.accounts.winfo_exists():
            self.accounts.lift()        
            self.accounts.focus_force()   
            return
 
        self.accounts = Accounts(self)
        self.accounts.protocol("WM_DELETE_WINDOW", self._on_accounts_close)
    def _on_accounts_close(self):
        # ... (keep your original _on_admin_close method exactly as is)
        self.accounts.destroy()
        self.accounts = None

    def _open_return(self):
        if self.return_items is not None and self.return_items.winfo_exists():
            self.return_items.lift()        
            self.return_items.focus_force()   
            return
        self.return_items = Return(self)
        self.return_items.protocol("WM_DELETE_WINDOW", self._on_return_close)
    def _on_return_close(self):
        # ... (keep your original _on_admin_close method exactly as is)
        self.return_items.destroy()
        self.return_items = None
    def _refresh(self):
        # ... (keep your original _refresh method exactly as is)
        self.ent_name.delete(0, tk.END)
        self._load_stocks()
    def _auto_refresh(self):
        self._load_stocks()
        self.after(10000, self._auto_refresh)
