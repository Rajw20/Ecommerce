import os
import tkinter as tk
from tkinter import ttk, messagebox

import requests
from dotenv import load_dotenv

load_dotenv()
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
PRODUCTS_URL = f"{API_BASE_URL}/products"


class ProductApp:
    def __init__(self, root):
        self.root = root
        self.root.title("E-Commerce | Product Management")
        self.root.geometry("900x600")
        self.root.minsize(720, 480)

        title = tk.Label(
            root, text="E-Commerce Product Management",
            font=("Segoe UI", 19, "bold")
        )
        title.pack(pady=(18, 12))

        form = ttk.LabelFrame(root, text="Add a product", padding=12)
        form.pack(fill="x", padx=18, pady=8)

        self.name = tk.StringVar()
        self.category = tk.StringVar()
        self.price = tk.StringVar()
        self.stock = tk.StringVar()
        self.description = tk.StringVar()

        fields = [
            ("Product name", self.name),
            ("Category", self.category),
            ("Price", self.price),
            ("Stock", self.stock),
            ("Description", self.description),
        ]
        for index, (label, variable) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=index // 3 * 2, column=index % 3, sticky="w", padx=6, pady=(4, 0))
            ttk.Entry(form, textvariable=variable, width=27).grid(
                row=index // 3 * 2 + 1, column=index % 3, sticky="ew", padx=6, pady=(0, 8)
            )
        for column in range(3):
            form.columnconfigure(column, weight=1)

        actions = ttk.Frame(form)
        actions.grid(row=4, column=0, columnspan=3, sticky="e", padx=6, pady=5)
        ttk.Button(actions, text="Add product", command=self.add_product).pack(side="left", padx=5)
        ttk.Button(actions, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        toolbar = ttk.Frame(root)
        toolbar.pack(fill="x", padx=18, pady=(10, 4))
        ttk.Button(toolbar, text="Refresh products", command=self.load_products).pack(side="right")

        columns = ("id", "name", "category", "price", "stock", "description")
        self.table = ttk.Treeview(root, columns=columns, show="headings", height=13)
        headings = {
            "id": "ID", "name": "Product", "category": "Category",
            "price": "Price", "stock": "Stock", "description": "Description"
        }
        widths = {"id": 55, "name": 170, "category": 120, "price": 90, "stock": 70, "description": 250}
        for column in columns:
            self.table.heading(column, text=headings[column])
            self.table.column(column, width=widths[column], anchor="w")
        self.table.pack(fill="both", expand=True, padx=18, pady=(4, 18))

        self.load_products()

    def clear_form(self):
        for variable in (self.name, self.category, self.price, self.stock, self.description):
            variable.set("")

    def add_product(self):
        try:
            payload = {
                "product_name": self.name.get().strip(),
                "category": self.category.get().strip(),
                "price": float(self.price.get()),
                "stock": int(self.stock.get()),
                "description": self.description.get().strip(),
            }
            if not payload["product_name"] or not payload["category"]:
                raise ValueError("Product name and category are required.")
            if payload["price"] <= 0 or payload["stock"] < 0:
                raise ValueError("Price must be positive and stock cannot be negative.")

            response = requests.post(PRODUCTS_URL, json=payload, timeout=10)
            response.raise_for_status()
            messagebox.showinfo("Success", "Product added successfully.")
            self.clear_form()
            self.load_products()
        except ValueError as exc:
            messagebox.showwarning("Check product details", str(exc))
        except requests.RequestException as exc:
            messagebox.showerror("API error", f"Could not add product.\n{exc}")

    def load_products(self):
        try:
            response = requests.get(PRODUCTS_URL, timeout=10)
            response.raise_for_status()
            for item in self.table.get_children():
                self.table.delete(item)
            for product in response.json():
                self.table.insert("", "end", values=(
                    product["product_id"], product["product_name"],
                    product["category"], f'{product["price"]:.2f}',
                    product["stock"], product["description"]
                ))
        except requests.RequestException as exc:
            messagebox.showerror(
                "Connection error",
                "Could not contact the API. Start FastAPI first:\n"
                "python -m uvicorn backend.main:app --reload\n\n"
                f"Details: {exc}"
            )


def run_app():
    root = tk.Tk()
    ProductApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()
