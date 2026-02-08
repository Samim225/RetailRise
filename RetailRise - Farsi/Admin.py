import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from pymongo import MongoClient, ASCENDING
from bson import ObjectId

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["store"]
col = db["selling"]

col.create_index([("created_at", ASCENDING)])
class Admin(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("📦 StoreFlow Admin Panel")
        self.geometry("1000x700")
        self.resizable(True, True)
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors
        self.bg_color = "#f8f9fa"
        self.sidebar_color = "#2c3e50"
        self.accent_color = "#3498db"
        self.success_color = "#2ecc71"
        self.warning_color = "#e74c3c"
        
        # Configure styles
        self._configure_styles()
        
        self._row_id_map = []
        self._selected_doc_id = None
        self.stats_data = []

        self._build_ui()
        self._load_stocks()
        self._refresh_db()

    def _configure_styles(self):
        """Configure custom styles for the application"""
        self.style.configure('Sidebar.TFrame', background=self.sidebar_color)
        self.style.configure('Sidebar.TLabel', background=self.sidebar_color, foreground='white', font=('Segoe UI', 10))
        self.style.configure('Title.TLabel', font=('Segoe UI', 24, 'bold'), foreground=self.sidebar_color)
        self.style.configure('Card.TFrame', background='white', relief='solid', borderwidth=1)
        self.style.configure('CardHeader.TLabel', font=('Segoe UI', 11, 'bold'), foreground=self.sidebar_color)
        
        # Button styles
        self.style.configure('Accent.TButton', background=self.accent_color, foreground='white', borderwidth=0)
        self.style.map('Accent.TButton',
                      background=[('active', '#2980b9')])
        
        self.style.configure('Success.TButton', background=self.success_color, foreground='white', borderwidth=0)
        self.style.map('Success.TButton',
                      background=[('active', '#27ae60')])
        
        self.style.configure('Warning.TButton', background=self.warning_color, foreground='white', borderwidth=0)
        self.style.map('Warning.TButton',
                      background=[('active', '#c0392b')])
        
        # Treeview style
        self.style.configure('Custom.Treeview', 
                           background='white',
                           foreground='black',
                           rowheight=25,
                           fieldbackground='white',
                           bordercolor='#e0e0e0',
                           borderwidth=0)
        
        self.style.configure('Custom.Treeview.Heading',
                           background='#f1f1f1',
                           foreground=self.sidebar_color,
                           relief='flat',
                           font=('Segoe UI', 10, 'bold'))
        
        self.style.map('Custom.Treeview.Heading',
                      background=[('active', '#e8e8e8')])

    def _build_ui(self):
        # Configure root window background
        self.configure(background=self.bg_color)
        
        # Create main container
        main_container = ttk.Frame(self)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="داشبورد", style='Title.TLabel')
        title_label.pack(side='left')
        
        # Stats bar
        self.stats_frame = ttk.Frame(main_container, style='Card.TFrame')
        self.stats_frame.pack(fill='x', pady=(0, 20))


      
        # Create stats cards
        
        
        # Main content area
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill='both', expand=True)
        
        # Configure grid for content
        content_frame.columnconfigure(0, weight=1, minsize=400)
        content_frame.columnconfigure(1, weight=2)
        content_frame.rowconfigure(0, weight=1)
        
        # Left Panel - Product Form
        self._left_panel(content_frame)
        
        # Right Panel - Product Table
        self._right_panel(content_frame)
        
        # Footer with quick actions
        footer_frame = ttk.Frame(main_container)
        footer_frame.pack(fill='x', pady=(20, 0))
        
        ttk.Separator(footer_frame, orient='horizontal').pack(fill='x', pady=(0, 10))
        
        quick_actions = ttk.Frame(footer_frame)
        quick_actions.pack()
        
        ttk.Button(quick_actions, text="🔄 تازه سازی", command=self._load_stocks).pack(side='left', padx=5)
     
        self._load_stocks()
    def _left_panel(self, parent):
        left_frame = ttk.Frame(parent, style='Card.TFrame')
        left_frame.grid(row=0, column=0, sticky='nsew', padx=(0, 15))
        
        # Header
        header = ttk.Frame(left_frame)
        header.pack(fill='x', padx=20, pady=(15, 10))
        
        ttk.Label(header, text="➕ اضافه ", style='CardHeader.TLabel').pack(side='left')
        
        # Form container
        form_frame = ttk.Frame(left_frame)
        form_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Product Name
        ttk.Label(form_frame, text="نام محصول *", font=('Segoe UI', 9, 'bold')).grid(
            row=0, column=0, sticky='w', pady=(0, 5))
        
        self.ent_name = ttk.Entry(form_frame, font=('Segoe UI', 10))
        self.ent_name.grid(row=1, column=0, sticky='ew', pady=(0, 15))
        
        # Stock and Price in same row
        stock_price_frame = ttk.Frame(form_frame)
        stock_price_frame.grid(row=2, column=0, sticky='ew', pady=(0, 15))
        stock_price_frame.columnconfigure(0, weight=1, pad=10)
        stock_price_frame.columnconfigure(1, weight=1, pad=10)
        
        ttk.Label(stock_price_frame, text="تعداد/مقدار *", font=('Segoe UI', 9, 'bold')).grid(
            row=0, column=0, sticky='w')
        self.ent_stocks = ttk.Entry(stock_price_frame, font=('Segoe UI', 10))
        self.ent_stocks.grid(row=1, column=0, sticky='ew')
        
        ttk.Label(stock_price_frame, text="قیمت ($) *", font=('Segoe UI', 9, 'bold')).grid(
            row=0, column=1, sticky='w')
        self.ent_price = ttk.Entry(stock_price_frame, font=('Segoe UI', 10))
        self.ent_price.grid(row=1, column=1, sticky='ew')
        
        # Product Cost
        ttk.Label(form_frame, text="هزینه شده ($)", font=('Segoe UI', 9, 'bold')).grid(
            row=3, column=0, sticky='w', pady=(0, 5))
        self.ent_product_cost = ttk.Entry(form_frame, font=('Segoe UI', 10))
        self.ent_product_cost.grid(row=4, column=0, sticky='ew', pady=(0, 15))
        
        # Profit From Checkbox
        ttk.Label(form_frame, text="سود واحد($)", font=('Segoe UI', 9, 'bold')).grid(
            row=5, column=0, sticky='w', pady=(0, 5))
        self.ent_product_profit = ttk.Entry(form_frame, font=('Segoe UI', 10))
        self.ent_product_profit.grid(row=6, column=0, sticky='ew', pady=(0, 15))
        self.is_KG = tk.BooleanVar(value=False,)
        self.chk_admitted = ttk.Checkbutton(form_frame,text="KG", variable=self.is_KG, ).grid(row=6,column=1,)

        
        # Button Section
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=7, column=0, sticky='ew', pady=(10, 0))
        
        # Primary Actions
        primary_buttons = ttk.Frame(button_frame)
        primary_buttons.pack(fill='x', pady=(0, 10))
        
        ttk.Button(primary_buttons, text="➕ اضافه کردن", 
                  style='Success.TButton',
                  command=self._on_add).pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(primary_buttons, text="✏️ آپدیت", 
                  style='Accent.TButton',
                  command=self._on_update).pack(side='left', fill='x', expand=True, padx=5)
        
        # Secondary Actions
        secondary_buttons = ttk.Frame(button_frame)
        secondary_buttons.pack(fill='x')
        
        ttk.Button(secondary_buttons, text="🗑️ حذف محصول",
                  style='Warning.TButton',
                  command=self._on_delete).pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(secondary_buttons, text="🗑️ پاک کردن فرم",
                  command=self._clear_form).pack(side='left', fill='x', expand=True, padx=5)
        third_buttons = ttk.Frame(button_frame)
        third_buttons.pack(fill='x', pady=10)
        
        ttk.Button(third_buttons, text="🔄️ تازه سازی",
                  command=self._refresh_db).pack(side='left', fill='x', expand=True, padx=5)
        
        form_frame.columnconfigure(0, weight=1)


    def _right_panel(self, parent):
        right_frame = ttk.Frame(parent, style='Card.TFrame')
        right_frame.grid(row=0, column=1, sticky='nsew')
        
        # Header with search
        header_frame = ttk.Frame(right_frame)
        header_frame.pack(fill='x', padx=20, pady=(15, 10))
        
        ttk.Label(header_frame, text="📦 محصولات", style='CardHeader.TLabel').pack(side='left')
        
        # Search frame
        search_frame = ttk.Frame(header_frame)
        search_frame.pack(side='right')
        
     
        
        # Treeview with container
        tree_container = ttk.Frame(right_frame)
        tree_container.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Define columns
        columns = ("name", "stock", "price", "cost", "profit", "last_updated")
        
        # Create Treeview
        self.tree = ttk.Treeview(
            tree_container,
            columns=columns,
            show="headings",
            height=18,
            style='Custom.Treeview'
        )
        
        # Configure headings
        headings = [
            ("نام محصول", 200),
            ("مقدار/تعداد", 80),
            ("قیمت", 100),
            ("هزینه", 100),
            ("سود واحد", 100),
            ("آخرین آپدیت", 150)
        ]
        self.tree.bind("<<TreeviewSelect>>",self._on_select_row)
        
        for col, (text, width) in zip(columns, headings):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, minwidth=width,anchor='center')
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout for tree and scrollbars
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        # Status bar
        status_frame = ttk.Frame(right_frame)
        status_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        ttk.Separator(status_frame, orient='horizontal').pack(fill='x', pady=(0, 10))
        
        status_label = ttk.Label(status_frame, text="Ready", font=('Segoe UI', 9), foreground='#666')
        status_label.pack(side='left')
        
        ttk.Label(status_frame, text="🟢 Connected to MongoDB", 
                 font=('Segoe UI', 9), foreground='#2ecc71').pack(side='right')

    # ---------------- DATA ----------------
    def _load_stocks(self):
    
            
        self.tree.delete(*self.tree.get_children())
        col.delete_one({"stock" : {"$lt" : 1}})
        for d in col.find().sort("created_at", ASCENDING):
            profit = d.get("profit_from", "No")
            cost = f"${d.get('product_cost', 0)}" if d.get('product_cost') else "-"
            last_updated = d.get("created_at", datetime.utcnow()).strftime("%Y-%m-%d %H:%M")
            try:
             self.tree.insert(
                "",
                tk.END,
                values=(d["name"], d["stocks"], f"${d['price']}", cost, profit, last_updated)
            )
            except Exception as e:
                messagebox.showerror("database error call supports: 0701300768")
            self._row_id_map.append(d["_id"])
            count = col.count_documents({"stocks" : {"$gt" : -1}})
            active = col.count_documents({"stocks" : {"$gt" : 0}})
        
            pipeline = [
            {"$match": {"stocks": {"$gt": 0}}},
            {"$group": {"_id": None, "total_stock": {"$sum": "$stocks"}}},

            ]   
        
            total_stock_list = list(col.aggregate(pipeline))
            total_stock = total_stock_list[0]['total_stock']
      
        
        total_value = 0
        for i in col.find({"stocks" : {"$gt" : 0}}):
            res = i["stocks"] * i["price"]
            total_value += res
        if total_value == 0:
            self.stats_data = [
            ("📊 مجموع محصولات", 0, "#3498db"), 
            ("📦 مجموع تعدد", 0, "#2ecc71"),
            ("💰 مجموع قیمت", 0, "#9b59b6"),
            ("📈 محصولات فعال", 0, "#e67e22")
            ]

        else:
    
            self.stats_data = [
        ("📊 مجموع محصولات", count, "#3498db"), 
        ("📦 مجموع تعدد", total_stock, "#2ecc71"),
        ("💰 مجموع قیمت", total_value, "#9b59b6"),
        ("📈 محصولات فعال", active, "#e67e22")
        ]
        for i, (label, value, color) in enumerate(self.stats_data):
            card = ttk.Frame(self.stats_frame, style='Card.TFrame')
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            self.stats_frame.columnconfigure(i, weight=1)
        
            
            ttk.Label(card, text=label, font=('Segoe UI', 9), foreground='#666').pack(pady=(10, 5))
            ttk.Label(card, text=value, font=('Segoe UI', 20, 'bold'), foreground=color).pack(pady=(0, 10))
     

    # ---------------- ACTIONS ----------------
    def _on_add(self):
        try:
            name = self.ent_name.get().strip()
            if self.is_KG == False:
                stocks = int(self.ent_stocks.get())
            else:
                stocks = float(self.ent_stocks.get())
                
            price = int(self.ent_price.get())
            profit_from = int(self.ent_product_profit.get().strip())
            product_cost = int(self.ent_product_cost.get()) if self.ent_product_cost.get() else 0
            
        except ValueError:
            messagebox.showerror("Error", "مقدار باید عدد باشد")
            return
        if not name:
            messagebox.showerror("Error", "نام را وارد کنید")
            return
        if not stocks:
            messagebox.showerror("Error", "مقدار باید عدد باشد")
            return
        if not price:
            messagebox.showerror("Error", "قیمت را وارد کنید!")
            return
        if not product_cost:
            messagebox.showerror("Error", "هزینه شده را وارد کنید")
            return
        col.insert_one({
            "name": name,
            "stocks": stocks,
            "price": price,
            "profit_from": profit_from,
            "product_cost": product_cost,
            "KG" : self.is_KG.get(),
            "created_at": datetime.utcnow()
        })

        
        self._clear_form()
        self._load_stocks()

    def _on_select_row(self, _):
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        values = item['values']
        
        if values:
            self._selected_doc_id = self._row_id_map[self.tree.index(sel[0])]
            
            product = col.find_one({"_id": ObjectId(self._selected_doc_id)})
            
            self.ent_name.delete(0, tk.END)
            self.ent_stocks.delete(0, tk.END)
            self.ent_price.delete(0, tk.END)
            self.ent_product_cost.delete(0, tk.END)
            self.ent_product_profit.delete(0, tk.END)
            self.is_KG.set(False)

            
            self.ent_name.insert(0, product["name"])
            self.ent_stocks.insert(0, product["stocks"])
            self.ent_price.insert(0, product["price"])
            self.ent_product_cost.insert(0, product.get("product_cost", ""))
            self.ent_product_profit.insert(0, product.get("profit_from", ""))
            self.is_KG.set(product["KG"])

    def _on_update(self):
        if not self._selected_doc_id:
            messagebox.showwarning("Select", "Select a product")
            return

        col.update_one(
            {"_id": ObjectId(self._selected_doc_id)},
            {"$set": {
                "name": self.ent_name.get(),
                "stocks": int(self.ent_stocks.get()),
                "price": int(self.ent_price.get()),
                "profit_from": int(self.ent_product_profit.get()),
                "product_cost": int(self.ent_product_cost.get()) if self.ent_product_cost.get() else 0
            }}
        )
        self._load_stocks()

    def _on_delete(self):
        if not self._selected_doc_id:
            return
        col.delete_one({"_id": ObjectId(self._selected_doc_id)})
        self._clear_form()
        self._load_stocks()

    def _clear_form(self):
        self._selected_doc_id = None
        for e in (self.ent_name, self.ent_stocks, self.ent_price, self.ent_product_cost,self.ent_product_profit):
            e.delete(0, tk.END)
        self.is_KG.set(False)
    
    def _refresh_db(self):
        self._load_stocks()  # Call it once immediately
        self.after(6000, self._refresh_db)  # Schedule next call in 2 seconds (2000ms)