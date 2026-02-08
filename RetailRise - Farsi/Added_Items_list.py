import tkinter as tk
from tkinter import ttk, messagebox
from pymongo import MongoClient, ASCENDING
import os
from bson import ObjectId
from datetime import datetime

# ===== DATABASE =====
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["store"]
col = db["selling"]

Sell_Menu = db["Sell_Menu"]
sell_history = db["sell_history"]


class Items_list(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        
        self.title("🛒 سبد")
        self.geometry("450x600")
        self.resizable(False, False)
        
        # Simple color scheme
        self.bg_color = "#f0f2f5"
        self.card_bg = "white"
        self.primary = "#4a6fa5"
        self.success = "#4CAF50"
        self.warning = "#FF9800"
        self.danger = "#F44336"
        
        self.configure(bg=self.bg_color)
        
        self._row_id_map = []
        self._selected_doc_id = None
        
        self._create_widgets()
        self._load_stocks()
        
        # Auto-refresh
        self.after(5000, self._auto_refresh)
    
    def _auto_refresh(self):
        self._load_stocks()
        self.after(1000, self._auto_refresh)
    
    def _create_widgets(self):
        # Title Bar
        title_frame = tk.Frame(self, bg=self.primary, height=60)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        tk.Label(
            title_frame,
            text="🛒 سبد خرید",
            font=("Arial", 18, "bold"),
            bg=self.primary,
            fg="white"
        ).pack(side="left", padx=20, pady=18)
        
        # Close button
        tk.Button(
            title_frame,
            text="✕",
            command=self.destroy,
            bg="white",
            fg=self.primary,
            font=("Arial", 12),
            relief="flat",
            width=3,
            cursor="hand2"
        ).pack(side="right", padx=15, pady=15)
        
        # Summary Card
        summary_frame = tk.Frame(self, bg=self.card_bg, relief="flat")
        summary_frame.pack(fill="x", padx=20, pady=15)
        
        # Calculate totals
        total_items = 0
        total_value = 0
        for item in Sell_Menu.find({"stock": {"$gt": 0}}):
            total_items += item.get("stock", 0)
            total_value += item.get("total", 0)
        
        # Summary info
        self.info_text = f"📦 {total_items} محصول  •  💰 ${total_value:,.2f}"
        tk.Label(
            summary_frame,
            text=self.info_text,
            font=("Arial", 11),
            bg=self.card_bg,
            fg="#555"
        ).pack(pady=12)
        
        # Items List Frame
        list_frame = tk.Frame(self, bg=self.card_bg, relief="flat")
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        
        # List Header
        header_frame = tk.Frame(list_frame, bg="#f8f9fa", height=35)
        header_frame.pack(fill="x", pady=(0, 8))
        
        headers = ["محصول", "تعداد", "قیمت", "جمع کل"]
        for i, header in enumerate(headers):
            tk.Label(
                header_frame,
                text=header,
                font=("Arial", 10, "bold"),
                bg="#f8f9fa",
                fg=self.primary
            ).grid(row=0, column=i, padx=10, pady=8, sticky="w" if i == 0 else "e")
            header_frame.columnconfigure(i, weight=1)
        
        # Scrollable list area
        list_container = tk.Frame(list_frame, bg=self.card_bg)
        list_container.pack(fill="both", expand=True)
        
        # Canvas for scrolling
        canvas = tk.Canvas(list_container, bg=self.card_bg, highlightthickness=0, height=250)
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        self.items_frame = tk.Frame(canvas, bg=self.card_bg)
        
        self.items_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.items_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Action Buttons
        actions_frame = tk.Frame(self, bg=self.bg_color)
        actions_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Button Row 1
        row1 = tk.Frame(actions_frame, bg=self.bg_color)
        row1.pack(fill="x", pady=(0, 8))
        
        tk.Button(
            row1,
            text="✅ فروش انتخابی",
            command=self._buy_product,
            bg=self.success,
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            height=2,
            cursor="hand2"
        ).pack(side="left", fill="x", expand=True, padx=2)
        
        tk.Button(
            row1,
            text="💵 فروش همه",
            command=self._buy_all,
            bg="#8E44AD",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            height=2,
            cursor="hand2"
        ).pack(side="left", fill="x", expand=True, padx=2)
        
        # Button Row 2
        row2 = tk.Frame(actions_frame, bg=self.bg_color)
        row2.pack(fill="x")
        
        tk.Button(
            row2,
            text="↩️ برداشت انتخاب شده",
            command=self._return_one,
            bg=self.warning,
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            height=2,
            cursor="hand2"
        ).pack(side="left", fill="x", expand=True, padx=2)
        
        tk.Button(
            row2,
            text="🗑️ Clear All",
            command=self._return_all,
            bg=self.danger,
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            height=2,
            cursor="hand2"
        ).pack(side="left", fill="x", expand=True, padx=2)
        
        # Footer
        footer = tk.Frame(self, bg="#e9ecef", height=40)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        
        tk.Label(
            footer,
            text="🔄 Auto-refresh • Double-click to select",
            font=("Arial", 9),
            bg="#e9ecef",
            fg="#666"
        ).pack(side="left", padx=15, pady=10)
        
        tk.Button(
            footer,
            text="Refresh",
            command=self._load_stocks,
            bg="white",
            fg=self.primary,
            font=("Arial", 9),
            relief="flat",
            padx=10,
            cursor="hand2"
        ).pack(side="right", padx=15, pady=8)
    
    def _load_stocks(self):
        # Clear existing items
        for widget in self.items_frame.winfo_children():
            widget.destroy()
        
        self._row_id_map.clear()
        
        # Get all cart items
        items = list(Sell_Menu.find({"stock": {"$gt": 0}}).sort("created_at", ASCENDING))
        
        if not items:
            # Show empty message
            tk.Label(
                self.items_frame,
                text="🛒 سبد خالی است",
                font=("Arial", 11),
                bg=self.card_bg,
                fg="#999",
                pady=20
            ).pack()
            self.title("🛒 سبد (خالی است)")
            return
        
        # Display each item
        for idx, item in enumerate(items):
            item_frame = tk.Frame(self.items_frame, bg=self.card_bg)
            item_frame.pack(fill="x", pady=2)
            
            # Store item ID
            self._row_id_map.append(item["_id"])
            
            # Make frame selectable
            item_frame.bind("<Button-1>", lambda e, i=idx: self._select_item(i))
            item_frame.bind("<Double-Button-1>", lambda e, i=idx: self._select_item(i))
            
            # Highlight selected item
            if idx == 0:  # Auto-select first item
                item_frame.configure(bg="#e8f4f8")
                self._selected_doc_id = item["_id"]
            
            # Product name
            tk.Label(
                item_frame,
                text=item["name"][:20] + ("..." if len(item["name"]) > 20 else ""),
                font=("Arial", 10),
                bg=item_frame.cget("bg"),
                fg="#333",
                anchor="w",
                width=15
            ).grid(row=0, column=0, padx=10, pady=8, sticky="w")
            
            # Quantity
            tk.Label(
                item_frame,
                text=str(item["stock"]),
                font=("Arial", 10, "bold"),
                bg=item_frame.cget("bg"),
                fg=self.primary
            ).grid(row=0, column=1, padx=10, pady=8)
            
            # Unit price
            unit_price = item['total'] / item['stock'] if item['stock'] > 0 else 0
            tk.Label(
                item_frame,
                text=f"${unit_price:.2f}",
                font=("Arial", 10),
                bg=item_frame.cget("bg"),
                fg="#666"
            ).grid(row=0, column=2, padx=10, pady=8)
            
            # Total
            tk.Label(
                item_frame,
                text=f"${item['total']:,.2f}",
                font=("Arial", 10, "bold"),
                bg=item_frame.cget("bg"),
                fg=self.success
            ).grid(row=0, column=3, padx=10, pady=8)
            
            # Configure grid columns
            for i in range(4):
                item_frame.columnconfigure(i, weight=1)
        
        # Update title
        self.title(f"🛒 سبد({len(items)} محصول دارد)")
    
    def _select_item(self, index):
        # Reset all item backgrounds
        for widget in self.items_frame.winfo_children():
            widget.configure(bg=self.card_bg)
        
        # Highlight selected item
        selected_frame = self.items_frame.winfo_children()[index]
        selected_frame.configure(bg="#e8f4f8")
        
        # Store selected ID
        self._selected_doc_id = self._row_id_map[index]
    
    def _buy_product(self):
        if not self._selected_doc_id:
            messagebox.showwarning("Select Item", "لطفا محصول را انتخاب کنید")
            return
        
        Product = Sell_Menu.find_one(self._selected_doc_id)
        if not Product:
            return
        
        Current_stock = Product["stock"]
        
        # Confirm sale
        confirm = messagebox.askyesno(
            "Confirm Sale",
            f"فروش {Current_stock} دانه {Product['name']} به ${Product['total']:,.2f}?"
        )
        
        if not confirm:
            return
        
        try:
            # Update status
            
            
            # Update stock
            col.update_one(
                {"_id": ObjectId(self._selected_doc_id)},
                {"$inc": {"stocks": - Current_stock}},
                upsert=True
            )
            
            # Track sales history
            existing = sell_history.find_one({"_id": ObjectId(self._selected_doc_id)})
            if existing:
                sell_history.update_one({"_id": ObjectId(self._selected_doc_id)}, {"$inc": {'balance': Product["total"]}}, upsert=True)
                sell_history.update_one({"_id": ObjectId(self._selected_doc_id)}, {"$inc": {'profit': Product["profit"]}}, upsert=True)
                sell_history.update_one(
                    {"_id": ObjectId(self._selected_doc_id)},
                    {"$inc": {"total_sold": Current_stock}}
                )
            else:
                sell_history.insert_one({
                    "_id": ObjectId(self._selected_doc_id),
                    "name": Product["name"],
                    "total_sold": Current_stock,
                    "balance" : Product["total"],
                     "profit": Product["profit"],
                    "last_sold": datetime.utcnow()
                })
            
            # Update cart
            Sell_Menu.update_one(
                {"_id": ObjectId(self._selected_doc_id)},
                {"$inc": {"stock": - Current_stock}},
                upsert=True
            )
            Sell_Menu.delete_one({"_id": ObjectId(self._selected_doc_id)})
            
            messagebox.showinfo("Success", f"فروخته شد {Current_stock} محصول {Product['name']}")
            self._load_stocks()
            
        except Exception as e:
            messagebox.showerror("Error", f"خطا: {str(e)}")
    
    def _buy_all(self):
        items_count = Sell_Menu.count_documents({"stock": {"$gt": 0}})
        if items_count == 0:
            messagebox.showinfo("خالی", "سبد خالی است")
            return
        
        total_value = sum(item.get("total", 0) for item in Sell_Menu.find({"stock": {"$gt": 0}}))
        
        confirm = messagebox.askyesno(
            "Sell All",
            f"Sell all {items_count} items for ${total_value:,.2f}?"
        )
        
        if not confirm:
            return
        
        try:
            for item in Sell_Menu.find({"stock": {"$gt": 0}}):
                current = item["stock"]

                # Update stock
                col.update_one(
                    {"_id": ObjectId(item["_id"])},
                    {"$inc": {"stocks": - current}},
                    upsert=True
                )
                
                # Track sales
                existing = sell_history.find_one({"_id": ObjectId(item["_id"])})
                if existing:
                    sell_history.update_one(
                        {"_id": ObjectId(item["_id"])},
                        {"$inc": {"total_sold": current}}
                    )
                    sell_history.update_one({"_id": ObjectId(item["_id"])}, {"$inc": {'total_sold': current}}, upsert=True)
                    sell_history.update_one({"_id": ObjectId(item["_id"])}, {"$inc": {'balance': item["total"]}}, upsert=True)
                    sell_history.update_one({"_id": ObjectId(item["_id"])}, {"$inc": {'profit': item["profit"]}}, upsert=True)
                else:
                    sell_history.insert_one({
                        "_id": ObjectId(item["_id"]),
                        "name": item["name"],
                        "total_sold": current,
                        "balance": item["total"],
                        "profit": item["profit"],
                       
                        "last_sold": datetime.utcnow()
                    })
                
                # Remove from cart
                Sell_Menu.delete_one({"_id": ObjectId(item["_id"])})
            
            messagebox.showinfo("Success", f"فرخته شد {items_count} محصول به مقدار ${total_value:,.2f}")
            self._load_stocks()
            
        except Exception as e:
            messagebox.showerror("Error", f"خطا: {str(e)}")
    
    def _return_one(self):
        if not self._selected_doc_id:
            messagebox.showwarning("Select Item", "لطفا محصول را انتخاب کنید")
            return
        
        Product = Sell_Menu.find_one(self._selected_doc_id)
        if not Product:
            return
        
        confirm = messagebox.askyesno(
            "Remove Item",
            f"برداشت {Product['stock']} دانه {Product['name']} از سبد?"
        )
        
        if not confirm:
            return
        
        Sell_Menu.delete_one({"_id": ObjectId(self._selected_doc_id)})
        self._load_stocks()
    
    def _return_all(self):
        items_count = Sell_Menu.count_documents({"stock": {"$gt": 0}})
        if items_count == 0:
            messagebox.showinfo("Empty", "سبد خالی است")
            return
        
        confirm = messagebox.askyesno(
            "Clear Cart",
            f"بازگشت  {items_count} محصول از سبد?"
        )
        
        if not confirm:
            return
        
        Sell_Menu.delete_many({"stock": {"$gt": 0}})
        self._load_stocks()

