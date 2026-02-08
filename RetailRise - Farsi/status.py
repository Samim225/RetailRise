import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pymongo import MongoClient, ASCENDING
import os
from bson import ObjectId
from datetime import datetime


MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")

client = MongoClient(MONGO_URL)
db = client["store"]
col = db["selling"]
Sell_Menu = db["Sell_Menu"]
sell_history = db["sell_history"]


class Status(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("📊 RetailRise - داشبورد")
        self.geometry("900x700")
        self.resizable(True, True)
        
        # Color scheme (6-character hex only)
        self.colors = {
            "primary": "#1a237e",
            "secondary": "#283593",
            "success": "#00c853",
            "warning": "#ff9100",
            "danger": "#f44336",
            "info": "#2196f3",
            "purple": "#7b1fa2",
            "bg": "#f5f7fa",
            "card_bg": "#ffffff",
            "text_primary": "#263238",
            "text_secondary": "#607d8b",
            "border": "#e0e0e0",
            "light_success": "#e8f5e9",  # Light green
            "light_info": "#e3f2fd",    # Light blue
            "light_danger": "#ffebee",  # Light red
            "light_purple": "#f3e5f5"   # Light purple
        }
        
        # Configure window
        self.configure(bg=self.colors["bg"])
        
        self._row_id_map = []
        self.total_sold = 0
        
        self.ui()
        self.load()
        self._start_live_updates()

    def ui(self):
        # Create main container
        main_container = tk.Frame(self, bg=self.colors["bg"])
        main_container.pack(fill="both", expand=True)
        
        # ========== HEADER ==========
        header = tk.Frame(main_container, bg=self.colors["primary"], height=80)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        # Left side: Logo and title
        left_header = tk.Frame(header, bg=self.colors["primary"])
        left_header.pack(side="left", padx=30, pady=20)
        
        tk.Label(
            left_header,
            text="📈",
            font=("Segoe UI", 28),
            bg=self.colors["primary"],
            fg="white"
        ).pack(side="left")
        
        title_container = tk.Frame(left_header, bg=self.colors["primary"])
        title_container.pack(side="left", padx=15)
        
        tk.Label(
            title_container,
            text="داشبود RetailRise",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["primary"],
            fg="white"
        ).pack(anchor="w")
        
        tk.Label(
            title_container,
            text="آمار دوکان",
            font=("Segoe UI", 10),
            bg=self.colors["primary"],
            fg="#bbdefb"
        ).pack(anchor="w")
        
        # Right side: Refresh button
        right_header = tk.Frame(header, bg=self.colors["primary"])
        right_header.pack(side="right", padx=30, pady=20)
        
        refresh_btn = tk.Button(
            right_header,
            text="🔄 تازه سازی",
            command=self.load,
            bg="#1565c0",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            bd=0
        )
        refresh_btn.pack(side="left", padx=5)
        
        # Add hover effect
        refresh_btn.bind("<Enter>", lambda e: refresh_btn.configure(bg="#0d47a1"))
        refresh_btn.bind("<Leave>", lambda e: refresh_btn.configure(bg="#1565c0"))
        
        # ========== MAIN CONTENT ==========
        content = tk.Frame(main_container, bg=self.colors["bg"])
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Top Row - Key Metrics
        self._create_key_metrics(content)
        
        # Middle Row - Profit Analysis
        self._create_profit_analysis(content)
        
        # Bottom Row - Details
        self._create_details_section(content)
        
        # ========== FOOTER ==========
        footer = tk.Frame(main_container, bg="#eceff1", height=50)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        
        # Status bar
        self.status_label = tk.Label(
            footer,
            text="🟢 Connected to database • Last updated: Just now",
            font=("Segoe UI", 9),
            bg="#eceff1",
            fg="#546e7a"
        )
        self.status_label.pack(side="left", padx=30, pady=15)
        
        # Time display
        self.time_label = tk.Label(
            footer,
            text=self._get_current_time(),
            font=("Segoe UI", 9),
            bg="#eceff1",
            fg="#546e7a"
        )
        self.time_label.pack(side="right", padx=30, pady=15)
        
        # Update time every second
        self._update_time()

    def _create_key_metrics(self, parent):
        # Container for key metrics
        metrics_frame = tk.Frame(parent, bg=self.colors["bg"])
        metrics_frame.pack(fill="x", pady=(0, 20))
        
        # Configure grid with 4 equal columns
        for i in range(4):
            metrics_frame.columnconfigure(i, weight=1, uniform="metric_cols")
        
        # Define metrics with light background colors
        self.metrics = [
            {
                "title": "کیف پول",
                "icon": "💰",
                "color": self.colors["success"],
                "bg_color": self.colors["light_success"],
                "value_var": tk.StringVar(value="$0"),
                "description": "مجموع درآمد"
            },
            {
                "title": " فروخته شده",
                "icon": "📦",
                "color": self.colors["info"],
                "bg_color": self.colors["light_info"],
                "value_var": tk.StringVar(value="0"),
                "description": "تعداد محصولات فروخته شده"
            },
            {
                "title": "خرج و مخارج",
                "icon": "📉",
                "color": self.colors["danger"],
                "bg_color": self.colors["light_danger"],
                "value_var": tk.StringVar(value="$0"),
                "description": "مصرف های دوکان"
            },
            {
                "title": "سود خالص",
                "icon": "📈",
                "color": self.colors["purple"],
                "bg_color": self.colors["light_purple"],
                "value_var": tk.StringVar(value="$0"),
                "description": "فایده بعد مخارج"
            }
        ]
        
        # Create metric cards
        for i, metric in enumerate(self.metrics):
            card = self._create_metric_card(metrics_frame, metric)
            card.grid(row=0, column=i, padx=(0, 10) if i < 3 else (0, 0), sticky="nsew")
            # Make cards expandable
            metrics_frame.rowconfigure(0, weight=1)

    def _create_metric_card(self, parent, metric):
        # Create card frame
        card = tk.Frame(
            parent,
            bg=self.colors["card_bg"],
            highlightbackground=self.colors["border"],
            highlightthickness=1
        )
        
        # Make card expandable
        card.grid_propagate(False)
        
        # Card content
        content = tk.Frame(card, bg=self.colors["card_bg"], padx=15, pady=15)
        content.pack(fill="both", expand=True)
        
        # Top row: Icon with light background
        top_row = tk.Frame(content, bg=self.colors["card_bg"])
        top_row.pack(fill="x", pady=(0, 15))
        
        # Icon with colored background
        icon_frame = tk.Frame(top_row, bg=metric["bg_color"], width=40, height=40)
        icon_frame.pack_propagate(False)
        icon_frame.pack(side="left")
        
        tk.Label(
            icon_frame,
            text=metric["icon"],
            font=("Segoe UI", 16),
            bg=metric["bg_color"],
            fg=metric["color"]
        ).pack(expand=True)
        
        # Title
        tk.Label(
            top_row,
            text=metric["title"],
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["text_secondary"],
            padx=10
        ).pack(side="left")
        
        # Value (big number)
        tk.Label(
            content,
            textvariable=metric["value_var"],
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["text_primary"]
        ).pack(pady=(5, 5))
        
        # Description
        tk.Label(
            content,
            text=metric["description"],
            font=("Segoe UI", 10),
            bg=self.colors["card_bg"],
            fg=self.colors["text_secondary"]
        ).pack()
        
        return card

    def _create_profit_analysis(self, parent):
        profit_frame = tk.Frame(parent, bg=self.colors["bg"])
        profit_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # Configure grid with 2 equal columns
        profit_frame.columnconfigure(0, weight=1, uniform="profit_cols")
        profit_frame.columnconfigure(1, weight=1, uniform="profit_cols")
        profit_frame.rowconfigure(0, weight=1)
        
        # Left: Income Card
        income_card = self._create_income_card(profit_frame)
        income_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # Right: Expenses Card
        expenses_card = self._create_expenses_card(profit_frame)
        expenses_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        # Make cards expandable
        profit_frame.rowconfigure(0, weight=1)

    def _create_income_card(self, parent):
        card = tk.Frame(
            parent,
            bg=self.colors["card_bg"],
            highlightbackground=self.colors["border"],
            highlightthickness=1
        )
        
        # Card header
        header = tk.Frame(card, bg="#e8f5e9", height=40)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="💰درآمد",
            font=("Segoe UI", 12, "bold"),
            bg="#e8f5e9",
            fg=self.colors["success"]
        ).pack(side="left", padx=20, pady=10)
        
        # Content
        content = tk.Frame(card, bg="white")
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        self.income_label = tk.Label(
            content,
            text="$0.00",
            font=("Segoe UI", 32, "bold"),
            bg="white",
            fg=self.colors["success"]
        )
        self.income_label.pack(expand=True)
        
        tk.Label(
            content,
            text="درآمد ناخالص",
            font=("Segoe UI", 12),
            bg="white",
            fg=self.colors["text_secondary"]
        ).pack()
        
        return card

    def _create_expenses_card(self, parent):
        card = tk.Frame(
            parent,
            bg=self.colors["card_bg"],
            highlightbackground=self.colors["border"],
            highlightthickness=1
        )
        
        # Card header
        header = tk.Frame(card, bg="#ffebee", height=40)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="📉 خرج شده",
            font=("Segoe UI", 12, "bold"),
            bg="#ffebee",
            fg=self.colors["danger"]
        ).pack(side="left", padx=20, pady=10)
        
        # Content
        content = tk.Frame(card, bg="white")
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        self.expenses_label = tk.Label(
            content,
            text="$0.00",
            font=("Segoe UI", 32, "bold"),
            bg="white",
            fg=self.colors["danger"]
        )
        self.expenses_label.pack(expand=True)
        
        tk.Label(
            content,
            text="مصرف شده",
            font=("Segoe UI", 12),
            bg="white",
            fg=self.colors["text_secondary"]
        ).pack()
        
        return card

    def _create_details_section(self, parent):
        details_frame = tk.Frame(parent, bg=self.colors["bg"])
        details_frame.pack(fill="both", expand=True)
        
        # Net Profit Card
        profit_card = tk.Frame(
            details_frame,
            bg=self.colors["card_bg"],
            highlightbackground=self.colors["border"],
            highlightthickness=1
        )
        profit_card.pack(fill="both", expand=True)
        
        # Card header
        header = tk.Frame(profit_card, bg="#f3e5f5", height=40)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
       
        
        # Content
        content = tk.Frame(profit_card, bg="white")
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Left side: Profit value
        left_frame = tk.Frame(content, bg="white")
        left_frame.pack(side="left", fill="both", expand=True)
        
        self.net_profit_label = tk.Label(
            left_frame,
            text="$0.00",
            font=("Segoe UI", 36, "bold"),
            bg="white",
            fg=self.colors["text_primary"]
        )
        self.net_profit_label.pack(pady=20)
        
        tk.Label(
            left_frame,
            text="فایده خالص = درآمود- خرج شده",
            font=("Segoe UI", 12),
            bg="white",
            fg=self.colors["text_secondary"]
        ).pack()
        
        # Right side: Status
        right_frame = tk.Frame(content, bg="white")
        right_frame.pack(side="right", fill="both", expand=True, padx=(50, 0))
        
        # Status indicator
        self.profit_status = tk.Label(
            right_frame,
            text="● درحال حساب کردن",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg=self.colors["text_secondary"]
        )
        self.profit_status.pack(anchor="w", pady=(20, 10))
        
        # Efficiency
        self.efficiency_label = tk.Label(
            right_frame,
            text="Profit Margin: 0%",
            font=("Segoe UI", 12),
            bg="white",
            fg=self.colors["info"]
        )
        self.efficiency_label.pack(anchor="w", pady=5)
        
        # Performance indicator
        self.performance_label = tk.Label(
            right_frame,
            text="سرعت: نرمال",
            font=("Segoe UI", 12),
            bg="white",
            fg=self.colors["text_secondary"]
        )
        self.performance_label.pack(anchor="w", pady=5)
        
        # Last update
        self.update_label = tk.Label(
            right_frame,
            text="Updated: Just now",
            font=("Segoe UI", 10),
            bg="white",
            fg=self.colors["text_secondary"]
        )
        self.update_label.pack(anchor="w", pady=(20, 0))

    def _get_current_time(self):
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _update_time(self):
        self.time_label.config(text=self._get_current_time())
        self.after(1000, self._update_time)

    def _start_live_updates(self):
        # Schedule first update
        self.after(1000, self._update_live)

    def _update_live(self):
        # Update status every 30 seconds
        self.load()
        self.after(30000, self._update_live)

    # ========== DATA LOADING ==========
    def load(self):
        try:
            self._row_id_map = []
            
            # Get all documents from the collection
            result = list(sell_history.aggregate([
             {
            "$group": {
            "_id": None,
            "total_balance": { "$sum": "$balance" },
            "total_sold": { "$sum": "$total_sold" }
            }
            }
            ]))

            if not result:
                total_balance = 0
                total_sold = 0
            else:
                total_balance = result[0]["total_balance"]
                total_sold = result[0]["total_sold"]

                
            
            cost_result = list(col.aggregate([
            {
            "$group": {
            "_id": None,
            "total_costs": { "$sum": "$product_cost" }
            }
            }
            ]))

            total_costs = cost_result[0]["total_costs"] if cost_result else 0
         
            # Update key metrics
            self.metrics[0]["value_var"].set(f"${total_balance:,}")
            self.metrics[1]["value_var"].set(f"{total_sold:,}")
            self.metrics[2]["value_var"].set(f"${total_costs:,}")
            
            # Calculate profit
            profit = total_balance - total_costs
            product_profit = list(sell_history.aggregate([
             {
            "$group": {
            "_id": None,
            "total_profit": { "$sum": "$profit" },
 
            }
            }
            ]))
            if not product_profit:
                total_profit = 0
            else:
                total_profit = product_profit[0]["total_profit"]

            self.metrics[3]["value_var"].set(f"${profit:,}")
            
            # Update detailed labels
            self.income_label.config(text=f"${total_profit:,}")
            self.expenses_label.config(text=f"${total_costs:,}")
            self.net_profit_label.config(text=f"${profit:,}")
            
            # Update status
            if profit <= 0:
                self.net_profit_label.config(fg=self.colors["danger"])
                self.profit_status.config(
                    text="● ضرر",
                    fg=self.colors["danger"]
                )
                
                # Calculate profit margin
                if total_balance > 0:
                    margin = (profit / total_balance) * 100
                    self.efficiency_label.config(
                        text=f"Profit Margin: {margin:.1f}%",
                        fg=self.colors["danger"]
                    )
                else:
                    self.efficiency_label.config(
                        text="Profit Margin: N/A",
                        fg=self.colors["danger"]
                    )
                
                self.performance_label.config(
                    text="Performance: Critical",
                    fg=self.colors["danger"]
                )
            else:
                self.net_profit_label.config(fg=self.colors["success"])
                self.profit_status.config(
                    text="● فایده",
                    fg=self.colors["success"]
                )
                
                # Calculate profit margin
                if total_balance > 0:
                    margin = (profit / total_balance) * 100
                    self.efficiency_label.config(
                        text=f"Profit Margin: {margin:.1f}%",
                        fg=self.colors["success"]
                    )
                else:
                    self.efficiency_label.config(
                        text="Profit Margin: N/A",
                        fg=self.colors["success"]
                    )
                
                self.performance_label.config(
                    text="Performance: Excellent",
                    fg=self.colors["success"]
                )
            
            # Update timestamp
            current_time = datetime.now().strftime('%H:%M:%S')
            self.update_label.config(text=f"Updated: {current_time}")
            self.status_label.config(
                text=f"🟢 Data loaded • Last updated: {current_time}"
            )
            
            # Update window title
            self.title(f"📊 RetailRise Dashboard | Net: ${profit:,}")
            
        except Exception as e:
            self.status_label.config(
                text=f"🔴 Error loading data: {str(e)[:50]}...",
                fg=self.colors["danger"]
            )