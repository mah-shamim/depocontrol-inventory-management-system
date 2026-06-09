import tkinter as tk
from tkinter import ttk
from models.product import Product


class ProductForm(tk.Toplevel):
    def __init__(self, parent, product=None, on_save=None):
        super().__init__(parent)
        self.product = product if product else Product()
        self.on_save = on_save

        self.title("Product Form" if not product else "Edit Product")
        self.geometry("400x500")
        self.resizable(False, False)

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create form elements"""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="Name:").grid(
            row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(main_frame, width=30)
        self.name_entry.grid(row=0, column=1, sticky=tk.EW, pady=5)

        ttk.Label(main_frame, text="Description:").grid(
            row=1, column=0, sticky=tk.W, pady=5)
        self.desc_entry = tk.Text(main_frame, width=30, height=4)
        self.desc_entry.grid(row=1, column=1, sticky=tk.EW, pady=5)

        ttk.Label(main_frame, text="Category:").grid(
            row=2, column=0, sticky=tk.W, pady=5)
        self.category_entry = ttk.Entry(main_frame, width=30)
        self.category_entry.grid(row=2, column=1, sticky=tk.EW, pady=5)

        ttk.Label(main_frame, text="Price:").grid(
            row=3, column=0, sticky=tk.W, pady=5)
        self.price_entry = ttk.Entry(main_frame, width=30)
        self.price_entry.grid(row=3, column=1, sticky=tk.EW, pady=5)

        ttk.Label(main_frame, text="Stock:").grid(
            row=4, column=0, sticky=tk.W, pady=5)
        self.stock_entry = ttk.Spinbox(main_frame, from_=0, to=10000, width=27)
        self.stock_entry.grid(row=4, column=1, sticky=tk.EW, pady=5)

        ttk.Label(main_frame, text="Minimum Stock:").grid(
            row=5, column=0, sticky=tk.W, pady=5)
        self.min_stock_entry = ttk.Spinbox(
            main_frame, from_=0, to=10000, width=27)
        self.min_stock_entry.grid(row=5, column=1, sticky=tk.EW, pady=5)

        ttk.Label(main_frame, text="Barcode:").grid(
            row=6, column=0, sticky=tk.W, pady=5)
        self.barcode_entry = ttk.Entry(main_frame, width=30)
        self.barcode_entry.grid(row=6, column=1, sticky=tk.EW, pady=5)

        ttk.Label(main_frame, text="Reason for stock change:").grid(row=7, column=0, sticky=tk.W, pady=5)
        self.reason_entry = ttk.Entry(main_frame, width=30)
        self.reason_entry.grid(row=7, column=1, sticky=tk.EW, pady=5)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=8, column=0, columnspan=2, pady=10)

        ttk.Button(button_frame, text="Save",
                   command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel",
                   command=self.destroy).pack(side=tk.LEFT, padx=5)

        main_frame.columnconfigure(1, weight=1)

    def load_data(self):
        """Load product data in the form"""
        if self.product.id:
            self.name_entry.insert(0, self.product.name)
            self.desc_entry.insert("1.0", self.product.description)
            self.category_entry.insert(0, self.product.category)
            self.price_entry.insert(0, str(self.product.price))
            self.stock_entry.delete(0, tk.END)
            self.stock_entry.insert(0, str(self.product.stock))
            self.min_stock_entry.delete(0, tk.END)
            self.min_stock_entry.insert(0, str(self.product.min_stock))
            self.barcode_entry.insert(0, self.product.barcode)

    def save(self):
        """Save form data in database"""
        try:
            self.product.name = self.name_entry.get()
            self.product.description = self.desc_entry.get(
                "1.0", tk.END).strip()
            self.product.category = self.category_entry.get()
            self.product.price = float(self.price_entry.get())
            self.product.stock = int(self.stock_entry.get())
            self.product.min_stock = int(self.min_stock_entry.get())
            self.product.barcode = self.barcode_entry.get()
            reason = self.reason_entry.get()

            if self.on_save:
                self.on_save(self.product, reason)

            self.destroy()
        except ValueError as e:
            tk.messagebox.showerror("Error", f"Invalid data: {e}")
