import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from pathlib import Path
import os
import sys
import subprocess
import tempfile
import html

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "coffee_shop.db"

BG = "#F5F0E8"
DARK = "#3B2A20"
BROWN = "#795548"
ACCENT = "#C58B55"
WHITE = "#FFFFFF"
GREEN = "#477A55"
RED = "#B64B42"


def rupiah(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")


def db_connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    with db_connect() as con:
        cur = con.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            barcode TEXT UNIQUE,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_date TEXT NOT NULL,
            cashier TEXT NOT NULL,
            subtotal INTEGER NOT NULL,
            discount INTEGER NOT NULL,
            total INTEGER NOT NULL,
            paid INTEGER NOT NULL,
            change_amount INTEGER NOT NULL)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS transaction_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price INTEGER NOT NULL,
            line_total INTEGER NOT NULL)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS stock_history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            movement TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            note TEXT,
            movement_date TEXT NOT NULL)""")

        cur.execute("SELECT COUNT(*) FROM users")
        if cur.fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO users(username,password,role) VALUES(?,?,?)",
                [("admin", "admin123", "Admin"), ("kasir", "kasir123", "Kasir")]
            )

        # Katalog awal ditambahkan dengan INSERT OR IGNORE agar:
        # 1) database baru langsung memiliki banyak pilihan menu;
        # 2) database lama otomatis mendapat menu tambahan tanpa menghapus data;
        # 3) menu yang sudah ada atau pernah diedit tidak diduplikasi.
        sample = [
            # COFFEE - espresso based
            ("899100100001", "Americano", "Coffee", 18000, 40),
            ("899100100002", "Cafe Latte", "Coffee", 23000, 35),
            ("899100100003", "Cappuccino", "Coffee", 22000, 30),
            ("899100100004", "Caramel Macchiato", "Coffee", 27000, 25),
            ("899200100005", "Kopi Susu Gula Aren", "Coffee", 22000, 30),
            ("899200100006", "Vanilla Latte", "Coffee", 25000, 25),
            ("899200100007", "Hazelnut Latte", "Coffee", 25000, 25),
            ("899200100008", "Mocha Latte", "Coffee", 26000, 25),
            ("899200100009", "Flat White", "Coffee", 24000, 20),
            ("899200100010", "Piccolo", "Coffee", 20000, 20),
            ("899200100011", "Long Black", "Coffee", 19000, 25),
            ("899200100012", "Affogato", "Coffee", 23000, 15),
            ("899200100013", "Butterscotch Latte", "Coffee", 26000, 20),
            ("899200100014", "Salted Caramel Coffee", "Coffee", 27000, 20),
            ("899200100015", "Coconut Coffee", "Coffee", 25000, 20),
            ("899200100016", "Es Kopi Pandan", "Coffee", 24000, 20),
            ("899200100017", "Es Kopi Jelly", "Coffee", 25000, 20),
            ("899200100018", "Es Kopi Regal", "Coffee", 26000, 20),

            # NON-COFFEE
            ("899200100019", "Matcha Latte", "Non-Coffee", 24000, 25),
            ("899200100020", "Chocolate", "Non-Coffee", 20000, 30),
            ("899200100021", "Red Velvet Latte", "Non-Coffee", 24000, 20),
            ("899200100022", "Taro Latte", "Non-Coffee", 22000, 20),
            ("899200100023", "Strawberry Milk", "Non-Coffee", 22000, 25),
            ("899200100024", "Cookies and Cream", "Non-Coffee", 25000, 20),
            ("899200100025", "Vanilla Milk", "Non-Coffee", 20000, 20),
            ("899200100026", "Choco Hazelnut", "Non-Coffee", 24000, 20),
            ("899200100027", "Mango Yakult", "Non-Coffee", 22000, 20),
            ("899200100028", "Blue Ocean", "Non-Coffee", 20000, 20),
            ("899200100029", "Matcha Strawberry", "Non-Coffee", 27000, 18),
            ("899200100030", "Thai Tea", "Non-Coffee", 18000, 25),

            # TEA AND FRESH DRINKS
            ("899200100031", "Original Tea", "Tea", 12000, 35),
            ("899200100032", "Lemon Tea", "Tea", 15000, 35),
            ("899200100033", "Lychee Tea", "Tea", 18000, 30),
            ("899200100034", "Peach Tea", "Tea", 18000, 30),
            ("899200100035", "Strawberry Tea", "Tea", 18000, 25),
            ("899200100036", "Apple Tea", "Tea", 17000, 25),
            ("899200100037", "Milk Tea", "Tea", 19000, 25),
            ("899200100038", "Lemon Honey", "Tea", 17000, 25),
            ("899200100039", "Lychee Yakult", "Fresh Drink", 22000, 20),
            ("899200100040", "Orange Juice", "Fresh Drink", 20000, 20),
            ("899200100041", "Avocado Juice", "Fresh Drink", 22000, 18),
            ("899200100042", "Watermelon Juice", "Fresh Drink", 18000, 20),
            ("899200100043", "Mango Juice", "Fresh Drink", 20000, 20),
            ("899200100044", "Mineral Water", "Fresh Drink", 7000, 50),

            # FRAPPE AND BLENDED
            ("899200100045", "Coffee Frappe", "Frappe", 28000, 18),
            ("899200100046", "Caramel Frappe", "Frappe", 30000, 18),
            ("899200100047", "Mocha Frappe", "Frappe", 30000, 18),
            ("899200100048", "Matcha Frappe", "Frappe", 29000, 18),
            ("899200100049", "Chocolate Frappe", "Frappe", 28000, 18),
            ("899200100050", "Cookies Frappe", "Frappe", 30000, 18),

            # RICE AND RICE BOWL
            ("899200100051", "Nasi Goreng Spesial", "Nasi", 28000, 20),
            ("899200100052", "Nasi Goreng Kampung", "Nasi", 25000, 20),
            ("899200100053", "Nasi Goreng Seafood", "Nasi", 32000, 15),
            ("899200100054", "Nasi Ayam Teriyaki", "Rice Bowl", 28000, 20),
            ("899200100055", "Rice Bowl Chicken Katsu", "Rice Bowl", 30000, 20),
            ("899200100056", "Rice Bowl Black Pepper", "Rice Bowl", 29000, 20),
            ("899200100057", "Rice Bowl Sambal Matah", "Rice Bowl", 29000, 20),
            ("899200100058", "Rice Bowl Salted Egg", "Rice Bowl", 32000, 18),
            ("899200100059", "Rice Bowl Beef yakiniku", "Rice Bowl", 35000, 15),
            ("899200100060", "Rice Bowl Korean Spicy", "Rice Bowl", 31000, 18),
            ("899200100061", "Chicken Katsu Curry Rice", "Nasi", 33000, 15),
            ("899200100062", "Chicken Mentai Rice", "Rice Bowl", 33000, 15),
            ("899200100063", "Nasi Ayam Geprek", "Nasi", 27000, 20),
            ("899200100064", "Nasi Ayam Bakar", "Nasi", 30000, 18),

            # OTHER MAIN DISHES
            ("899200100065", "Spaghetti Bolognese", "Pasta", 30000, 15),
            ("899200100066", "Spaghetti Carbonara", "Pasta", 32000, 15),
            ("899200100067", "Mac and Cheese", "Pasta", 28000, 15),
            ("899200100068", "Chicken Steak", "Food", 35000, 12),
            ("899200100069", "Chicken Wings BBQ", "Food", 30000, 15),
            ("899200100070", "Beef Burger", "Food", 32000, 15),
            ("899200100071", "Chicken Burger", "Food", 28000, 15),
            ("899200100072", "Hotdog", "Food", 22000, 15),
            ("899200100073", "Chicken Sandwich", "Food", 24000, 15),
            ("899200100074", "Club Sandwich", "Food", 28000, 12),

            # SNACKS
            ("899200100075", "French Fries", "Snack", 17000, 25),
            ("899200100076", "Curly Fries", "Snack", 20000, 20),
            ("899200100077", "Potato Wedges", "Snack", 19000, 20),
            ("899200100078", "Onion Rings", "Snack", 18000, 20),
            ("899200100079", "Chicken Nugget", "Snack", 20000, 20),
            ("899200100080", "Chicken Popcorn", "Snack", 22000, 20),
            ("899200100081", "Sausage Platter", "Snack", 23000, 15),
            ("899200100082", "Dimsum Mix", "Snack", 24000, 15),
            ("899200100083", "Cireng", "Snack", 15000, 20),
            ("899200100084", "Roti Bakar Cokelat", "Snack", 18000, 20),
            ("899200100085", "Roti Bakar Keju", "Snack", 19000, 20),
            ("899200100086", "Pisang Goreng", "Snack", 16000, 20),
            ("899200100087", "Pisang Cokelat", "Snack", 18000, 20),
            ("899200100088", "Nachos", "Snack", 22000, 15),
            ("899200100089", "Toast Garlic Bread", "Snack", 18000, 15),

            # CAKE, DESSERT, AND PASTRY
            ("899200100090", "Chocolate Cake", "Cake", 22000, 12),
            ("899200100091", "Red Velvet Cake", "Cake", 24000, 12),
            ("899200100092", "Cheesecake", "Cake", 26000, 12),
            ("899200100093", "Tiramisu", "Cake", 26000, 12),
            ("899200100094", "Carrot Cake", "Cake", 23000, 10),
            ("899200100095", "Brownies", "Dessert", 16000, 18),
            ("899200100096", "Fudgy Brownies", "Dessert", 19000, 15),
            ("899200100097", "Pudding Cokelat", "Dessert", 14000, 15),
            ("899200100098", "Panna Cotta", "Dessert", 20000, 12),
            ("899200100099", "Waffle", "Dessert", 22000, 15),
            ("899200100100", "Pancake", "Dessert", 23000, 15),
            ("899200100101", "Croissant Butter", "Pastry", 18000, 15),
            ("899200100102", "Croissant Cokelat", "Pastry", 22000, 15),
            ("899200100103", "Cinnamon Roll", "Pastry", 20000, 12),
            ("899200100104", "Donat Gula", "Pastry", 12000, 20),
            ("899200100105", "Donat Cokelat", "Pastry", 14000, 20),
        ]
        cur.executemany(
            "INSERT OR IGNORE INTO products(barcode,name,category,price,stock) VALUES(?,?,?,?,?)",
            sample
        )


class CoffeeShopApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Brew & Bite | Coffee Shop POS")
        self.root.geometry("1180x740")
        self.root.minsize(980, 620)
        self.root.configure(bg=BG)
        self.current_user = None
        self.cart = {}
        self.show_login()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, bg=BG, fg=DARK,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(parent, text=subtitle, bg=BG, fg="#806F62",
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 14))

    def show_login(self):
        self.clear()
        wrap = tk.Frame(self.root, bg=BG)
        wrap.pack(expand=True)
        panel = tk.Frame(wrap, bg=WHITE, padx=42, pady=36,
                         highlightbackground="#E5D9CC", highlightthickness=1)
        panel.pack()
        tk.Label(panel, text="☕", font=("Segoe UI Emoji", 38),
                 bg=WHITE, fg=BROWN).pack()
        tk.Label(panel, text="BREW & BITE", font=("Segoe UI", 24, "bold"),
                 bg=WHITE, fg=DARK).pack()
        tk.Label(panel, text="COFFEE SHOP POINT OF SALE", font=("Segoe UI", 9),
                 bg=WHITE, fg="#8A7768").pack(pady=(0, 24))

        tk.Label(panel, text="Username", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        username = ttk.Entry(panel, width=34, font=("Segoe UI", 11))
        username.pack(pady=(5, 14), ipady=6)
        tk.Label(panel, text="Password", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        password = ttk.Entry(panel, width=34, show="•", font=("Segoe UI", 11))
        password.pack(pady=(5, 18), ipady=6)

        def login(event=None):
            with db_connect() as con:
                user = con.execute(
                    "SELECT * FROM users WHERE username=? AND password=?",
                    (username.get().strip(), password.get())
                ).fetchone()
            if user:
                self.current_user = dict(user)
                self.show_main()
            else:
                messagebox.showerror("Login gagal", "Username atau password salah.")

        tk.Button(panel, text="MASUK", command=login, bg=BROWN, fg=WHITE,
                  activebackground=DARK, activeforeground=WHITE,
                  font=("Segoe UI", 10, "bold"), relief="flat",
                  cursor="hand2", width=30, pady=10).pack()
        password.bind("<Return>", login)
        tk.Label(panel, text="Admin: admin / admin123    |    Kasir: kasir / kasir123",
                 bg=WHITE, fg="#88796D", font=("Segoe UI", 8)).pack(pady=(18, 0))
        username.focus_set()

    def show_main(self):
        self.clear()
        self.cart = {}
        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg=DARK, width=215)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="☕ BREW & BITE", bg=DARK, fg="#F5E6D3",
                 font=("Segoe UI", 17, "bold")).pack(pady=(28, 4))
        tk.Label(sidebar, text="COFFEE SHOP POS", bg=DARK, fg="#CDB9A5",
                 font=("Segoe UI", 8)).pack(pady=(0, 28))

        content = tk.Frame(shell, bg=BG)
        content.pack(side="left", fill="both", expand=True)
        self.content = content

        pages = [
            ("Dashboard", self.page_dashboard),
            ("Transaksi Kasir", self.page_cashier),
            ("Data Produk", self.page_products),
            ("Barang Masuk", lambda: self.page_stock("Masuk")),
            ("Barang Keluar", lambda: self.page_stock("Keluar")),
            ("Laporan Penjualan", self.page_reports),
        ]
        for label, callback in pages:
            tk.Button(sidebar, text="  " + label, command=callback,
                      anchor="w", bg=DARK, fg=WHITE, activebackground=BROWN,
                      activeforeground=WHITE, relief="flat", bd=0,
                      font=("Segoe UI", 10), padx=18, pady=12,
                      cursor="hand2").pack(fill="x", padx=8, pady=2)

        tk.Frame(sidebar, bg="#6A5142", height=1).pack(fill="x", padx=15, pady=18)
        tk.Label(sidebar, text=f"Login: {self.current_user['username']} ({self.current_user['role']})",
                 bg=DARK, fg="#D9C9B9", font=("Segoe UI", 9)).pack(side="bottom", pady=(0, 8))
        tk.Button(sidebar, text="Logout", command=self.logout, bg="#5A4032",
                  fg=WHITE, activebackground="#704C3B", relief="flat",
                  font=("Segoe UI", 10), pady=10, cursor="hand2").pack(
                      side="bottom", fill="x", padx=12, pady=(0, 14))
        self.page_dashboard()

    def logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            self.current_user = None
            self.show_login()

    def page_base(self, title, subtitle=None):
        for w in self.content.winfo_children():
            w.destroy()
        page = tk.Frame(self.content, bg=BG, padx=26, pady=24)
        page.pack(fill="both", expand=True)
        self.heading(page, title, subtitle)
        return page

    def stat_card(self, parent, title, value, column):
        card = tk.Frame(parent, bg=WHITE, padx=18, pady=16,
                        highlightbackground="#E8DED3", highlightthickness=1)
        card.grid(row=0, column=column, sticky="nsew", padx=6)
        tk.Label(card, text=title, bg=WHITE, fg="#88796D",
                 font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(card, text=value, bg=WHITE, fg=DARK,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(8, 0))

    def page_dashboard(self):
        page = self.page_base("Dashboard", "Ringkasan aktivitas coffee shop hari ini.")
        today = date.today().isoformat()
        with db_connect() as con:
            sales = con.execute(
                "SELECT COALESCE(SUM(total),0) total, COUNT(*) trx FROM transactions WHERE substr(transaction_date,1,10)=?",
                (today,)
            ).fetchone()
            products = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
            low = con.execute("SELECT COUNT(*) FROM products WHERE stock<=5").fetchone()[0]
            best = con.execute("""
                SELECT product_name, SUM(quantity) qty
                FROM transaction_items ti JOIN transactions t ON ti.transaction_id=t.id
                WHERE substr(t.transaction_date,1,10)=?
                GROUP BY product_name ORDER BY qty DESC LIMIT 5
            """, (today,)).fetchall()

        cards = tk.Frame(page, bg=BG)
        cards.pack(fill="x", pady=(2, 18))
        for i in range(4):
            cards.grid_columnconfigure(i, weight=1)
        self.stat_card(cards, "PENJUALAN HARI INI", rupiah(sales["total"]), 0)
        self.stat_card(cards, "TRANSAKSI HARI INI", str(sales["trx"]), 1)
        self.stat_card(cards, "JUMLAH MENU", str(products), 2)
        self.stat_card(cards, "STOK MENIPIS (≤5)", str(low), 3)

        box = tk.Frame(page, bg=WHITE, padx=20, pady=18,
                       highlightbackground="#E8DED3", highlightthickness=1)
        box.pack(fill="both", expand=True)
        tk.Label(box, text="Menu Terlaris Hari Ini", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 12))
        tree = self.make_tree(box, ("menu", "qty"), ("Nama Menu", "Terjual"),
                              (500, 120))
        if best:
            for row in best:
                tree.insert("", "end", values=(row["product_name"], row["qty"]))
        else:
            tk.Label(box, text="Belum ada transaksi hari ini.",
                     bg=WHITE, fg="#88796D").pack(anchor="w", pady=8)

    def make_tree(self, parent, columns, headings, widths):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col, heading, width in zip(columns, headings, widths):
            tree.heading(col, text=heading)
            tree.column(col, width=width, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    def page_products(self):
        page = self.page_base("Data Produk", "Kelola menu makanan dan minuman coffee shop.")
        form = tk.Frame(page, bg=WHITE, padx=14, pady=12,
                        highlightbackground="#E8DED3", highlightthickness=1)
        form.pack(fill="x", pady=(0, 14))
        fields = {}
        specs = [("Barcode", "barcode"), ("Nama produk", "name"),
                 ("Kategori", "category"), ("Harga", "price"), ("Stok", "stock")]
        for i, (label, key) in enumerate(specs):
            tk.Label(form, text=label, bg=WHITE, fg=DARK,
                     font=("Segoe UI", 9, "bold")).grid(row=0, column=i, sticky="w", padx=5)
            ent = ttk.Entry(form, width=19)
            ent.grid(row=1, column=i, padx=5, pady=(4, 8), ipady=4)
            fields[key] = ent

        selected = {"id": None}
        tree = self.make_tree(page, ("barcode", "name", "category", "price", "stock"),
                              ("Barcode", "Nama Produk", "Kategori", "Harga", "Stok"),
                              (150, 250, 150, 130, 90))

        def refresh():
            tree.delete(*tree.get_children())
            with db_connect() as con:
                rows = con.execute("SELECT * FROM products ORDER BY name").fetchall()
            for r in rows:
                tree.insert("", "end", iid=str(r["id"]),
                            values=(r["barcode"] or "", r["name"], r["category"],
                                    rupiah(r["price"]), r["stock"]))

        def clear_form():
            selected["id"] = None
            for ent in fields.values():
                ent.delete(0, "end")

        def save():
            try:
                name = fields["name"].get().strip()
                category = fields["category"].get().strip()
                price = int(fields["price"].get())
                stock = int(fields["stock"].get())
                barcode = fields["barcode"].get().strip() or None
                if not name or not category or price < 0 or stock < 0:
                    raise ValueError
                with db_connect() as con:
                    if selected["id"]:
                        con.execute("""UPDATE products SET barcode=?,name=?,category=?,price=?,stock=?
                                       WHERE id=?""",
                                    (barcode, name, category, price, stock, selected["id"]))
                    else:
                        con.execute("""INSERT INTO products(barcode,name,category,price,stock)
                                       VALUES(?,?,?,?,?)""",
                                    (barcode, name, category, price, stock))
                refresh()
                clear_form()
            except sqlite3.IntegrityError:
                messagebox.showerror("Barcode", "Barcode sudah digunakan produk lain.")
            except ValueError:
                messagebox.showwarning("Input", "Isi nama, kategori, harga, dan stok dengan benar.")

        def select_row(event=None):
            item = tree.focus()
            if not item:
                return
            selected["id"] = int(item)
            with db_connect() as con:
                r = con.execute("SELECT * FROM products WHERE id=?", (selected["id"],)).fetchone()
            for key in fields:
                fields[key].delete(0, "end")
                fields[key].insert(0, "" if r[key] is None else str(r[key]))

        def delete():
            item = tree.focus()
            if not item:
                messagebox.showinfo("Pilih produk", "Pilih produk yang ingin dihapus.")
                return
            if messagebox.askyesno("Hapus", "Hapus produk terpilih?"):
                with db_connect() as con:
                    con.execute("DELETE FROM products WHERE id=?", (int(item),))
                refresh()
                clear_form()

        tree.bind("<<TreeviewSelect>>", select_row)
        buttons = tk.Frame(form, bg=WHITE)
        buttons.grid(row=2, column=0, columnspan=5, sticky="w", padx=5)
        tk.Button(buttons, text="Simpan", command=save, bg=BROWN, fg=WHITE,
                  relief="flat", padx=16, pady=6).pack(side="left", padx=(0, 6))
        tk.Button(buttons, text="Kosongkan", command=clear_form, bg="#E8DED3",
                  fg=DARK, relief="flat", padx=16, pady=6).pack(side="left", padx=6)
        tk.Button(buttons, text="Hapus Produk", command=delete, bg="#F4E4E1",
                  fg=RED, relief="flat", padx=16, pady=6).pack(side="left", padx=6)
        refresh()

    def page_stock(self, movement):
        page = self.page_base("Barang " + movement, f"Catat pergerakan stok produk ({movement.lower()}).")
        panel = tk.Frame(page, bg=WHITE, padx=20, pady=18,
                         highlightbackground="#E8DED3", highlightthickness=1)
        panel.pack(fill="x")
        with db_connect() as con:
            products = con.execute("SELECT id,name,stock FROM products ORDER BY name").fetchall()
        product_map = {f"{p['name']} (stok: {p['stock']})": p for p in products}
        tk.Label(panel, text="Pilih Produk", bg=WHITE, fg=DARK).grid(row=0, column=0, sticky="w")
        product_var = tk.StringVar()
        combo = ttk.Combobox(panel, textvariable=product_var, values=list(product_map),
                             width=42, state="readonly")
        combo.grid(row=1, column=0, padx=(0, 18), pady=(5, 15), ipady=4)
        tk.Label(panel, text="Jumlah", bg=WHITE, fg=DARK).grid(row=0, column=1, sticky="w")
        qty_entry = ttk.Entry(panel, width=16)
        qty_entry.grid(row=1, column=1, padx=(0, 18), pady=(5, 15), ipady=4)
        tk.Label(panel, text="Keterangan", bg=WHITE, fg=DARK).grid(row=0, column=2, sticky="w")
        note_entry = ttk.Entry(panel, width=34)
        note_entry.grid(row=1, column=2, pady=(5, 15), ipady=4)

        def save_movement():
            p = product_map.get(product_var.get())
            try:
                qty = int(qty_entry.get())
                if not p or qty <= 0:
                    raise ValueError
                with db_connect() as con:
                    current = con.execute("SELECT stock FROM products WHERE id=?", (p["id"],)).fetchone()["stock"]
                    if movement == "Keluar" and qty > current:
                        messagebox.showwarning("Stok tidak cukup", "Jumlah barang keluar melebihi stok.")
                        return
                    change = qty if movement == "Masuk" else -qty
                    con.execute("UPDATE products SET stock=stock+? WHERE id=?", (change, p["id"]))
                    con.execute("""INSERT INTO stock_history(product_id,product_name,movement,quantity,note,movement_date)
                                   VALUES(?,?,?,?,?,?)""",
                                (p["id"], p["name"], movement, qty, note_entry.get().strip(),
                                 datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                messagebox.showinfo("Berhasil", f"Data barang {movement.lower()} berhasil disimpan.")
                self.page_stock(movement)
            except ValueError:
                messagebox.showwarning("Input", "Pilih produk dan masukkan jumlah berupa angka positif.")

        tk.Button(panel, text=f"Simpan Barang {movement}", command=save_movement,
                  bg=BROWN, fg=WHITE, relief="flat", padx=18, pady=9).grid(
                      row=2, column=0, sticky="w")
        history_box = tk.Frame(page, bg=WHITE, padx=15, pady=12)
        history_box.pack(fill="both", expand=True, pady=(16, 0))
        tk.Label(history_box, text="Riwayat Stok", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))
        tree = self.make_tree(history_box, ("date", "name", "movement", "qty", "note"),
                              ("Tanggal", "Produk", "Jenis", "Jumlah", "Keterangan"),
                              (180, 220, 110, 90, 300))
        with db_connect() as con:
            rows = con.execute("SELECT * FROM stock_history WHERE movement=? ORDER BY id DESC",
                               (movement,)).fetchall()
        for r in rows:
            tree.insert("", "end", values=(r["movement_date"], r["product_name"],
                                           r["movement"], r["quantity"], r["note"] or ""))

    def page_cashier(self):
        page = self.page_base("Transaksi Kasir", "Pilih menu atau scan barcode untuk memasukkan pesanan.")
        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = tk.Frame(body, bg=WHITE, padx=15, pady=14, width=360,
                         highlightbackground="#E8DED3", highlightthickness=1)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        search_row = tk.Frame(left, bg=BG)
        search_row.pack(fill="x", pady=(0, 10))
        tk.Label(search_row, text="Scan barcode / cari menu", bg=BG, fg=DARK,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        search = ttk.Entry(search_row, font=("Segoe UI", 11))
        search.pack(fill="x", ipady=7, pady=(4, 0))

        products_frame = tk.Frame(left, bg=BG)
        products_frame.pack(fill="both", expand=True)
        canvas = tk.Canvas(products_frame, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(products_frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Label(right, text="Keranjang Pesanan", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        cart_tree = ttk.Treeview(right, columns=("name", "qty", "total"),
                                 show="headings", height=11)
        for c, h, w in [("name", "Menu", 145), ("qty", "Qty", 42), ("total", "Total", 110)]:
            cart_tree.heading(c, text=h)
            cart_tree.column(c, width=w, anchor="w")
        cart_tree.pack(fill="x", pady=(10, 8))

        summary = tk.Frame(right, bg=WHITE)
        summary.pack(fill="x")
        subtotal_var = tk.StringVar(value="Rp0")
        discount_var = tk.StringVar(value="0")
        total_var = tk.StringVar(value="Rp0")
        paid_var = tk.StringVar()
        change_var = tk.StringVar(value="Rp0")

        def summary_line(label, var, bold=False):
            row = tk.Frame(summary, bg=WHITE)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, bg=WHITE, fg=DARK,
                     font=("Segoe UI", 9, "bold" if bold else "normal")).pack(side="left")
            tk.Label(row, textvariable=var, bg=WHITE, fg=DARK,
                     font=("Segoe UI", 10, "bold" if bold else "normal")).pack(side="right")

        summary_line("Subtotal", subtotal_var)
        tax_var = tk.StringVar(value="Rp0")
        summary_line("Pajak (5%)", tax_var)
        discount_row = tk.Frame(summary, bg=WHITE)
        discount_row.pack(fill="x", pady=5)
        tk.Label(discount_row, text="Diskon (%)", bg=WHITE, fg=DARK).pack(side="left")
        discount_entry = ttk.Entry(discount_row, width=7, textvariable=discount_var)
        discount_entry.pack(side="right")
        summary_line("TOTAL", total_var, True)
        tk.Label(right, text="Uang Dibayar (Rp)", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(12, 3))
        paid_entry = ttk.Entry(right, textvariable=paid_var)
        paid_entry.pack(fill="x", ipady=5)
        tk.Label(right, text="Kembalian", bg=WHITE, fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 0))
        tk.Label(right, textvariable=change_var, bg=WHITE, fg=GREEN,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")

        def get_totals():
            subtotal = sum(p["price"] * p["qty"] for p in self.cart.values())
            try:
                percent = float(discount_var.get() or 0)
                if percent < 0 or percent > 100:
                    percent = 0
            except ValueError:
                percent = 0
            discount = int(subtotal * percent / 100)
            taxable_amount = subtotal - discount
            tax = int(round(taxable_amount * 0.05))
            return subtotal, discount, taxable_amount + tax

        def refresh_cart():
            cart_tree.delete(*cart_tree.get_children())
            for pid, item in self.cart.items():
                cart_tree.insert("", "end", iid=str(pid),
                                 values=(item["name"], item["qty"],
                                         rupiah(item["price"] * item["qty"])))
            subtotal, disc, total = get_totals()
            tax_amount = int(round((subtotal - disc) * 0.05))
            subtotal_var.set(rupiah(subtotal))
            tax_var.set(rupiah(tax_amount))
            total_var.set(rupiah(total))
            try:
                paid = int(paid_var.get() or 0)
            except ValueError:
                paid = 0
            change_var.set(rupiah(max(0, paid-total)))

        def add_product(product):
            if product["stock"] <= 0:
                messagebox.showwarning("Stok habis", f"{product['name']} sedang habis.")
                return
            pid = product["id"]
            if pid in self.cart:
                if self.cart[pid]["qty"] >= product["stock"]:
                    messagebox.showwarning("Stok", "Jumlah pesanan melebihi stok tersedia.")
                    return
                self.cart[pid]["qty"] += 1
            else:
                self.cart[pid] = {"name": product["name"], "price": product["price"],
                                  "qty": 1, "stock": product["stock"]}
            refresh_cart()

        def load_products(keyword=""):
            for w in inner.winfo_children():
                w.destroy()
            with db_connect() as con:
                rows = con.execute(
                    "SELECT * FROM products WHERE name LIKE ? OR barcode LIKE ? ORDER BY category,name",
                    (f"%{keyword}%", f"%{keyword}%")
                ).fetchall()
            for index, p in enumerate(rows):
                card = tk.Frame(inner, bg=WHITE, padx=12, pady=10,
                                highlightbackground="#E8DED3", highlightthickness=1)
                card.grid(row=index//3, column=index%3, sticky="nsew", padx=5, pady=5)
                tk.Label(card, text=p["category"].upper(), bg=WHITE, fg=ACCENT,
                         font=("Segoe UI", 8, "bold")).pack(anchor="w")
                tk.Label(card, text=p["name"], bg=WHITE, fg=DARK,
                         font=("Segoe UI", 10, "bold"), wraplength=150).pack(anchor="w", pady=5)
                tk.Label(card, text=rupiah(p["price"]), bg=WHITE, fg=BROWN,
                         font=("Segoe UI", 10)).pack(anchor="w")
                tk.Label(card, text=f"Stok: {p['stock']}", bg=WHITE, fg="#88796D",
                         font=("Segoe UI", 8)).pack(anchor="w", pady=3)
                tk.Button(card, text="Tambah +", command=lambda item=dict(p): add_product(item),
                          bg=BROWN, fg=WHITE, relief="flat", padx=10, pady=4).pack(
                              anchor="w", pady=(5, 0))
            for c in range(3):
                inner.grid_columnconfigure(c, weight=1)

        def scan_or_search(event=None):
            term = search.get().strip()
            if not term:
                return
            with db_connect() as con:
                p = con.execute("SELECT * FROM products WHERE barcode=?", (term,)).fetchone()
            if p:
                add_product(dict(p))
                search.delete(0, "end")
                load_products()
            else:
                load_products(term)

        def remove_item():
            selected = cart_tree.focus()
            if selected and selected in self.cart:
                del self.cart[int(selected)]
                refresh_cart()

        def change_qty(delta):
            selected = cart_tree.focus()
            if not selected or int(selected) not in self.cart:
                return
            pid = int(selected)
            new_qty = self.cart[pid]["qty"] + delta
            if new_qty <= 0:
                del self.cart[pid]
            elif new_qty <= self.cart[pid]["stock"]:
                self.cart[pid]["qty"] = new_qty
            else:
                messagebox.showwarning("Stok", "Jumlah melebihi stok.")
            refresh_cart()

        def update_change(event=None):
            refresh_cart()

        def checkout():
            if not self.cart:
                messagebox.showwarning("Keranjang kosong", "Tambahkan menu terlebih dahulu.")
                return
            subtotal, discount, total = get_totals()
            tax_amount = int(round((subtotal - discount) * 0.05))
            try:
                paid = int(paid_var.get())
            except ValueError:
                messagebox.showwarning("Pembayaran", "Masukkan nominal uang berupa angka.")
                return
            if paid < total:
                messagebox.showwarning("Pembayaran kurang", "Uang pembayaran belum mencukupi.")
                return
            change = paid - total
            now = datetime.now()
            receipt_items = [dict(item) for item in self.cart.values()]
            try:
                # Seluruh transaksi, pengurangan stok, dan riwayat stok
                # disimpan sebagai satu transaksi database.
                with db_connect() as con:
                    for pid, item in self.cart.items():
                        current = con.execute(
                            "SELECT stock, name FROM products WHERE id=?",
                            (pid,)
                        ).fetchone()
                        if not current or current["stock"] < item["qty"]:
                            messagebox.showerror(
                                "Stok tidak mencukupi",
                                f"Stok {item['name']} tidak mencukupi. "
                                "Silakan periksa dan perbarui stok."
                            )
                            return

                    cur = con.execute("""INSERT INTO transactions
                        (transaction_date,cashier,subtotal,discount,total,paid,change_amount)
                        VALUES(?,?,?,?,?,?,?)""",
                        (now.strftime("%Y-%m-%d %H:%M:%S"),
                         self.current_user["username"],
                         subtotal, discount, total, paid, change))
                    trx_id = cur.lastrowid

                    for pid, item in self.cart.items():
                        qty = int(item["qty"])
                        line_total = int(item["price"]) * qty

                        con.execute("""INSERT INTO transaction_items
                            (transaction_id,product_id,product_name,quantity,price,line_total)
                            VALUES(?,?,?,?,?,?)""",
                            (trx_id, pid, item["name"], qty,
                             item["price"], line_total))

                        # Kurangi stok hanya jika stok database masih mencukupi.
                        updated = con.execute(
                            "UPDATE products SET stock = stock - ? "
                            "WHERE id = ? AND stock >= ?",
                            (qty, pid, qty)
                        )
                        if updated.rowcount != 1:
                            raise RuntimeError(
                                f"Stok {item['name']} berubah atau tidak mencukupi."
                            )

                        # Catat pengurangan stok pada riwayat Barang Keluar.
                        con.execute("""INSERT INTO stock_history
                            (product_id,product_name,movement,quantity,note,movement_date)
                            VALUES(?,?,?,?,?,?)""",
                            (pid, item["name"], "Keluar", qty,
                             f"Penjualan transaksi #{trx_id}",
                             now.strftime("%Y-%m-%d %H:%M:%S")))

            except Exception as exc:
                messagebox.showerror(
                    "Transaksi gagal",
                    "Pembayaran belum tersimpan dan stok tidak diubah.\n\n"
                    f"Keterangan: {exc}"
                )
                return

            self.cart.clear()
            self.page_cashier()
            self.show_receipt(trx_id, now, subtotal, discount, tax_amount,
                              total, paid, change, receipt_items)

        discount_entry.bind("<KeyRelease>", update_change)
        paid_entry.bind("<KeyRelease>", update_change)
        search.bind("<Return>", scan_or_search)
        tk.Button(search_row, text="Cari / Scan", command=scan_or_search,
                  bg=BROWN, fg=WHITE, relief="flat", padx=12).pack(anchor="e", pady=5)
        cart_buttons = tk.Frame(right, bg=WHITE)
        cart_buttons.pack(fill="x", pady=(0, 8))
        tk.Button(cart_buttons, text="+ Qty", command=lambda: change_qty(1),
                  bg="#E8DED3", fg=DARK, relief="flat").pack(side="left", padx=(0, 5))
        tk.Button(cart_buttons, text="- Qty", command=lambda: change_qty(-1),
                  bg="#E8DED3", fg=DARK, relief="flat").pack(side="left", padx=5)
        tk.Button(cart_buttons, text="Hapus", command=remove_item,
                  bg="#F4E4E1", fg=RED, relief="flat").pack(side="left", padx=5)
        tk.Button(right, text="PROSES PEMBAYARAN", command=checkout,
                  bg=GREEN, fg=WHITE, activebackground="#356342",
                  relief="flat", font=("Segoe UI", 10, "bold"),
                  pady=11, cursor="hand2").pack(fill="x", side="bottom", pady=(12, 0))
        load_products()

    def show_receipt(self, trx_id, now, subtotal, discount, tax_amount,
                     total, paid, change, items):
        """Popup struk thermal dengan area scroll agar seluruh isi bisa dibaca."""
        popup = tk.Toplevel(self.root)
        popup.title(f"Struk Transaksi #{trx_id}")
        popup.configure(bg="#EAE5DE")
        popup.geometry("470x720")
        popup.minsize(390, 480)
        popup.transient(self.root)
        popup.grab_set()

        tk.Label(popup, text="PEMBAYARAN BERHASIL", bg="#EAE5DE", fg=GREEN,
                 font=("Segoe UI", 12, "bold")).pack(pady=(12, 8))

        # Area kertas dibuat di dalam Canvas + scrollbar supaya bagian bawah
        # struk tetap bisa dibaca meskipun ukuran layar kecil.
        body = tk.Frame(popup, bg="#EAE5DE")
        body.pack(fill="both", expand=True, padx=28, pady=(0, 10))
        canvas = tk.Canvas(body, bg="#EAE5DE", highlightthickness=0)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        paper = tk.Frame(canvas, bg="white", padx=25, pady=22,
                         highlightbackground="#D7D0C8", highlightthickness=1)
        paper_window = canvas.create_window((0, 0), window=paper, anchor="n")

        def update_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfigure(paper_window, width=max(300, canvas.winfo_width()-18))

        paper.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", update_scroll_region)

        receipt = tk.Frame(paper, bg="white")
        receipt.pack(fill="x", expand=True)

        def line(text, font=("Consolas", 9), anchor="w", pady=2, fg="#222222"):
            tk.Label(receipt, text=text, bg="white", fg=fg, font=font,
                     anchor=anchor, justify="left", wraplength=340).pack(
                         fill="x", pady=pady)

        line("BREW & BITE", ("Segoe UI", 17, "bold"), "center", 0, DARK)
        line("COFFEE SHOP", ("Segoe UI", 8), "center", 0, "#555555")
        line("Terima kasih sudah berkunjung", ("Segoe UI", 8),
             "center", (0, 9), "#555555")
        line("-" * 34, ("Consolas", 9), "center", 3)
        line(f"No. Transaksi : {trx_id}")
        line(f"Tanggal       : {now.strftime('%d-%m-%Y %H:%M')}")
        line(f"Kasir         : {self.current_user['username']}")
        line("-" * 34, ("Consolas", 9), "center", 4)

        for item in items:
            line(item["name"], ("Consolas", 9, "bold"), "w", (4, 0))
            line(f"{item['qty']} x {rupiah(item['price'])}",
                 ("Consolas", 9), "w", 0)
            line(rupiah(item["qty"] * item["price"]),
                 ("Consolas", 9), "e", (0, 2))

        line("-" * 34, ("Consolas", 9), "center", 4)

        def amount_row(label, value, bold=False):
            row = tk.Frame(receipt, bg="white")
            row.pack(fill="x", pady=2)
            font = ("Consolas", 9, "bold" if bold else "normal")
            tk.Label(row, text=label, bg="white", fg="#222",
                     font=font).pack(side="left")
            tk.Label(row, text=rupiah(value), bg="white", fg="#222",
                     font=font).pack(side="right")

        amount_row("Subtotal", subtotal)
        amount_row("Diskon", discount)
        amount_row("Pajak (5%)", tax_amount)
        amount_row("TOTAL", total, True)
        line("-" * 34, ("Consolas", 9), "center", 4)
        amount_row("Bayar", paid)
        amount_row("Kembalian", change, True)
        line("-" * 34, ("Consolas", 9), "center", 4)

        wifi_name = "BrewBite_FreeWiFi"
        wifi_password = "ngopidulu123"
        daily_messages = [
            "Kopi dulu, overthinking nanti.",
            "Semoga harimu se-manis latte ini!",
            "Main character energy starts with coffee.",
            "Pelan-pelan aja, yang penting tetap jalan.",
            "You deserve a little treat today!",
            "Semoga yang baik-baik mampir ke harimu.",
            "Recharge dulu, dunia bisa menunggu.",
            "Stay chill, sip your coffee.",
            "Hari ini milik kamu. Make it count!",
            "Jangan lupa istirahat dan bahagia.",
            "Satu langkah kecil tetap sebuah kemajuan.",
            "Capek boleh, tetap sayang diri sendiri ya!"
        ]
        daily_message = __import__("random").choice(daily_messages)

        line("WI-FI GRATIS", ("Segoe UI", 9, "bold"), "center", (5, 1), DARK)
        line(f"Nama: {wifi_name}", ("Consolas", 8), "center", 1, "#444444")
        line(f"Password: {wifi_password}", ("Consolas", 8), "center", 1, "#444444")
        line("-" * 34, ("Consolas", 9), "center", 5)
        line(f'"{daily_message}"', ("Segoe UI", 9, "bold"),
             "center", (2, 2), DARK)
        line("Thanks for stopping by. See you soon!", ("Segoe UI", 8),
             "center", (3, 0), "#555555")
        line("BREW & BITE - GOOD COFFEE, GOOD VIBES", ("Segoe UI", 7),
             "center", (5, 2), "#777777")
        line("==================================", ("Consolas", 8),
             "center", (2, 0), "#777777")
        line("Simpan struk ini sebagai bukti pembayaran.",
             ("Segoe UI", 8), "center", (2, 4), "#777777")

        # Mouse wheel juga dapat digunakan untuk menggulir isi struk.
        def wheel(event):
            if getattr(event, "delta", 0):
                canvas.yview_scroll(int(-event.delta / 120), "units")
        canvas.bind_all("<MouseWheel>", wheel)

        def close_popup():
            try:
                canvas.unbind_all("<MouseWheel>")
            except Exception:
                pass
            popup.destroy()

        def print_receipt():
            item_html = "".join(
                f"<p><b>{html.escape(i['name'])}</b><br>{i['qty']} x {rupiah(i['price'])}"
                f"<span style='float:right'>{rupiah(i['qty']*i['price'])}</span></p>"
                for i in items
            )
            doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
            @page{{size:58mm auto;margin:3mm}}
            body{{width:52mm;margin:auto;font:10px Consolas,monospace}}
            h2,p{{text-align:center;margin:4px 0}}
            .dash{{border-top:1px dashed #333;margin:7px 0}}
            .row{{display:flex;justify-content:space-between;margin:4px 0}}
            </style></head><body>
            <h2>BREW &amp; BITE</h2><p>COFFEE SHOP</p>
            <p>Terima kasih sudah berkunjung</p><div class="dash"></div>
            <div>No. Transaksi: {trx_id}</div>
            <div>Tanggal: {now.strftime('%d-%m-%Y %H:%M:%S')}</div>
            <div>Kasir: {html.escape(self.current_user['username'])}</div>
            <div class="dash"></div>{item_html}<div class="dash"></div>
            <div class="row"><span>Subtotal</span><b>{rupiah(subtotal)}</b></div>
            <div class="row"><span>Diskon</span><b>{rupiah(discount)}</b></div>
            <div class="row"><span>Pajak (5%)</span><b>{rupiah(tax_amount)}</b></div>
            <div class="row"><span>TOTAL</span><b>{rupiah(total)}</b></div>
            <div class="dash"></div>
            <div class="row"><span>Bayar</span><b>{rupiah(paid)}</b></div>
            <div class="row"><span>Kembalian</span><b>{rupiah(change)}</b></div>
            <div class="dash"></div><p><b>WI-FI GRATIS</b></p>
            <p>Nama: {wifi_name}</p><p>Password: {wifi_password}</p>
            <div class="dash"></div><p><b>{html.escape(daily_message)}</b></p>
            <p>Thanks for stopping by. See you soon!</p>
            <p>BREW &amp; BITE - GOOD COFFEE, GOOD VIBES</p>
            </body></html>"""
            try:
                with tempfile.NamedTemporaryFile(mode="w", suffix=".html",
                                                 encoding="utf-8", delete=False) as f:
                    f.write(doc)
                    temp_path = f.name
                if os.name == "nt":
                    os.startfile(temp_path, "print")
                    popup.after(60000, lambda: Path(temp_path).unlink(missing_ok=True))
                    messagebox.showinfo(
                        "Cetak struk",
                        "Perintah cetak dikirim ke aplikasi/printer default Windows."
                    )
                else:
                    messagebox.showinfo(
                        "Cetak struk",
                        "Cetak langsung tersedia melalui Windows."
                    )
                    Path(temp_path).unlink(missing_ok=True)
            except Exception as exc:
                messagebox.showerror("Gagal mencetak", str(exc))

        actions = tk.Frame(popup, bg="#EAE5DE")
        actions.pack(fill="x", padx=28, pady=(0, 14))
        tk.Button(actions, text="CETAK STRUK", command=print_receipt,
                  bg=BROWN, fg="white", relief="flat",
                  font=("Segoe UI", 9, "bold"), pady=9).pack(
                      side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(actions, text="TUTUP", command=close_popup,
                  bg="#D8C9BA", fg=DARK, relief="flat",
                  font=("Segoe UI", 9, "bold"), pady=9).pack(
                      side="left", fill="x", expand=True, padx=(5, 0))
        popup.protocol("WM_DELETE_WINDOW", close_popup)

    def report_rows(self, start_date="", end_date=""):
        query="SELECT * FROM transactions WHERE 1=1"; params=[]
        if start_date:
            query += " AND date(transaction_date) >= date(?)"; params.append(start_date)
        if end_date:
            query += " AND date(transaction_date) <= date(?)"; params.append(end_date)
        query += " ORDER BY id DESC"
        with db_connect() as con:
            return [dict(r) for r in con.execute(query,params).fetchall()]

    def export_report_excel(self, rows, start_date, end_date):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            from openpyxl.utils import get_column_letter
        except ImportError:
            messagebox.showerror("Library belum tersedia","Jalankan: py -m pip install openpyxl"); return
        from tkinter import filedialog
        path=filedialog.asksaveasfilename(title="Simpan laporan Excel",defaultextension=".xlsx",
              filetypes=[("Excel Workbook","*.xlsx")],initialfile="laporan_penjualan.xlsx")
        if not path:return
        wb=Workbook(); ws=wb.active; ws.title="Laporan Penjualan"
        ws.merge_cells("A1:H1"); ws["A1"]="LAPORAN PENJUALAN BREW & BITE"
        ws["A1"].font=Font(bold=True,size=15,color="FFFFFF")
        ws["A1"].fill=PatternFill("solid",fgColor="3B2A20"); ws["A1"].alignment=Alignment(horizontal="center")
        ws["A2"]="Periode"; ws["B2"]=f"{start_date or 'Semua'} s.d. {end_date or 'Semua'}"
        headers=["ID Transaksi","Tanggal","Kasir","Subtotal","Diskon","Total","Bayar","Kembalian"]
        for c,v in enumerate(headers,1):
            cell=ws.cell(4,c,v); cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="795548")
        for ri,r in enumerate(rows,5):
            for ci,v in enumerate([r['id'],r['transaction_date'],r['cashier'],r['subtotal'],r['discount'],r['total'],r['paid'],r['change_amount']],1): ws.cell(ri,ci,v)
        sr=len(rows)+6; ws.cell(sr,5,"TOTAL PENDAPATAN"); ws.cell(sr,6,sum(r['total'] for r in rows))
        ws.cell(sr+1,5,"JUMLAH TRANSAKSI"); ws.cell(sr+1,6,len(rows))
        for c,w in enumerate([14,22,16,16,14,16,16,16],1): ws.column_dimensions[get_column_letter(c)].width=w
        ws.freeze_panes="A5"; wb.save(path)
        messagebox.showinfo("Export berhasil",f"Laporan Excel disimpan di:\n{path}")

    def export_report_pdf(self, rows, start_date, end_date):
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        except ImportError:
            messagebox.showerror("Library belum tersedia","Jalankan: py -m pip install reportlab"); return
        from tkinter import filedialog
        path=filedialog.asksaveasfilename(title="Simpan laporan PDF",defaultextension=".pdf",
              filetypes=[("PDF","*.pdf")],initialfile="laporan_penjualan.pdf")
        if not path:return
        styles=getSampleStyleSheet(); doc=SimpleDocTemplate(path,pagesize=landscape(A4),rightMargin=28,leftMargin=28,topMargin=28,bottomMargin=28)
        story=[Paragraph("LAPORAN PENJUALAN BREW &amp; BITE",styles["Title"]),
               Paragraph(f"Periode: {start_date or 'Semua tanggal'} s.d. {end_date or 'Semua tanggal'}",styles["Normal"]),Spacer(1,14)]
        data=[["ID","Tanggal","Kasir","Subtotal","Diskon","Total","Bayar","Kembalian"]]
        for r in rows:data.append([str(r['id']),r['transaction_date'],r['cashier'],rupiah(r['subtotal']),rupiah(r['discount']),rupiah(r['total']),rupiah(r['paid']),rupiah(r['change_amount'])])
        if not rows:data.append(["-","Tidak ada transaksi pada periode ini","","","","","",""])
        table=Table(data,repeatRows=1); table.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#795548")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("GRID",(0,0),(-1,-1),0.4,colors.grey),
            ("FONTSIZE",(0,0),(-1,-1),8),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F5F0E8")]),
            ("VALIGN",(0,0),(-1,-1),"MIDDLE")])); story.extend([table,Spacer(1,14),
            Paragraph(f"<b>Total pendapatan: {rupiah(sum(r['total'] for r in rows))}</b>",styles["Normal"]),
            Paragraph(f"Jumlah transaksi: {len(rows)}",styles["Normal"])])
        doc.build(story); messagebox.showinfo("Export berhasil",f"Laporan PDF disimpan di:\n{path}")

    def page_reports(self):
        page=self.page_base("Laporan Penjualan","Filter transaksi berdasarkan tanggal, lalu ekspor ke Excel atau PDF.")
        filters=tk.Frame(page,bg=WHITE,padx=14,pady=12,highlightbackground="#E8DED3",highlightthickness=1)
        filters.pack(fill="x",pady=(0,12))
        start_var=tk.StringVar(); end_var=tk.StringVar()
        tk.Label(filters,text="Tanggal awal (YYYY-MM-DD)",bg=WHITE,fg=DARK,font=("Segoe UI",9,"bold")).grid(row=0,column=0,sticky="w",padx=(0,14))
        start_entry=ttk.Entry(filters,textvariable=start_var,width=20); start_entry.grid(row=1,column=0,sticky="w",padx=(0,18),pady=(5,0))
        tk.Label(filters,text="Tanggal akhir (YYYY-MM-DD)",bg=WHITE,fg=DARK,font=("Segoe UI",9,"bold")).grid(row=0,column=1,sticky="w",padx=(0,14))
        end_entry=ttk.Entry(filters,textvariable=end_var,width=20); end_entry.grid(row=1,column=1,sticky="w",padx=(0,18),pady=(5,0))
        summary=tk.Frame(page,bg=WHITE,padx=16,pady=12); summary.pack(fill="x",pady=(0,12))
        total_var=tk.StringVar(); count_var=tk.StringVar()
        tk.Label(summary,textvariable=total_var,bg=WHITE,fg=DARK,font=("Segoe UI",12,"bold")).pack(anchor="w")
        tk.Label(summary,textvariable=count_var,bg=WHITE,fg="#88796D",font=("Segoe UI",10)).pack(anchor="w",pady=(4,0))
        tree=self.make_tree(page,("id","date","cashier","subtotal","discount","total","paid","change"),
            ("ID","Tanggal","Kasir","Subtotal","Diskon","Total","Bayar","Kembalian"),(45,155,85,105,90,105,105,110))
        current_rows=[]
        def validated_period():
            a=start_var.get().strip(); b=end_var.get().strip()
            try:
                if a: datetime.strptime(a,"%Y-%m-%d")
                if b: datetime.strptime(b,"%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Format tanggal salah","Gunakan format YYYY-MM-DD, contoh 2026-12-08."); return None
            if a and b and a>b:
                messagebox.showerror("Periode tidak valid","Tanggal awal tidak boleh melewati tanggal akhir."); return None
            return a,b
        def refresh():
            nonlocal current_rows
            period=validated_period()
            if period is None:return
            a,b=period; current_rows=self.report_rows(a,b); tree.delete(*tree.get_children())
            for r in current_rows:
                tree.insert("","end",values=(r['id'],r['transaction_date'],r['cashier'],rupiah(r['subtotal']),rupiah(r['discount']),rupiah(r['total']),rupiah(r['paid']),rupiah(r['change_amount'])))
            total_var.set("Total pendapatan: "+rupiah(sum(r['total'] for r in current_rows)))
            count_var.set("Jumlah transaksi: "+str(len(current_rows)))
        def reset():
            start_var.set(""); end_var.set(""); refresh()
        def export_excel():
            period=validated_period()
            if period is None:return
            rows_to_export=self.report_rows(period[0],period[1])
            self.export_report_excel(rows_to_export,period[0],period[1])
        def export_pdf():
            period=validated_period()
            if period is None:return
            rows_to_export=self.report_rows(period[0],period[1])
            self.export_report_pdf(rows_to_export,period[0],period[1])
        btns=tk.Frame(filters,bg=WHITE); btns.grid(row=1,column=2,sticky="w",pady=(5,0))
        tk.Button(btns,text="CARI",command=refresh,bg=BROWN,fg="white",relief="flat",padx=16,pady=6).pack(side="left",padx=(0,6))
        tk.Button(btns,text="RESET",command=reset,bg="#E8DED3",fg=DARK,relief="flat",padx=16,pady=6).pack(side="left")
        exports=tk.Frame(page,bg=BG); exports.pack(fill="x",pady=10)
        tk.Button(exports,text="EXPORT EXCEL (.xlsx)",command=export_excel,bg=GREEN,fg="white",relief="flat",padx=16,pady=8).pack(side="left")
        tk.Button(exports,text="EXPORT PDF (.pdf)",command=export_pdf,bg=BROWN,fg="white",relief="flat",padx=16,pady=8).pack(side="left",padx=8)
        start_entry.bind("<Return>",lambda e:refresh()); end_entry.bind("<Return>",lambda e:refresh())
        refresh()


def main():
    init_database()
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 9),
                        background=WHITE, fieldbackground=WHITE)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                        background="#E8DED3", foreground=DARK)
        style.configure("TEntry", padding=5)
        style.configure("TCombobox", padding=5)
    except tk.TclError:
        pass
    CoffeeShopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
