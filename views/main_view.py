import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from controllers.inventory import InventoryController
from views.product_form import ProductForm
from views.movement_history import *


class MainView(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DepoControl - Inventory Management System")
        self.geometry("900x600+100+50")
        self.controller = InventoryController()

        self.create_widgets()
        self.load_products()
        self._setup_search_sort_ui()

    def create_widgets(self):
        """Create main window elements"""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        toolbar = ttk.Frame(main_frame)
        toolbar.pack(fill=tk.X, pady=5)

        ttk.Button(toolbar, text="Add Product",
                   command=self.add_product).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Edit Product",
                   command=self.edit_product).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Delete Product",
                   command=self.delete_product).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="View history",
                   command=self._show_movement_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Refresh list",
                   command=self.load_products).pack(side=tk.RIGHT, padx=2)

        self.tree = ttk.Treeview(main_frame, columns=(
            'ID', 'Name', 'Category', 'Price', 'Stock', 'Barcode'), show='headings')
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Category', text='Category')
        self.tree.heading('Price', text='Price')
        self.tree.heading('Stock', text='Stock')
        self.tree.heading('Barcode', text='Barcode')

        self.tree.column('ID', width=50, anchor=tk.CENTER)
        self.tree.column('Name', width=200)
        self.tree.column('Category', width=150)
        self.tree.column('Price', width=100, anchor=tk.E)
        self.tree.column('Stock', width=80, anchor=tk.CENTER)
        self.tree.column('Barcode', width=150)

        scrollbar = ttk.Scrollbar(
            self.tree, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_products(self):
        """Load products in treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        products = self.controller.get_all_products()
        for product in products:
            self.tree.insert('', tk.END, values=(
                product.id,
                product.name,
                product.category,
                f"${product.price:.2f}",
                product.stock,
                product.barcode
            ))

    def add_product(self):
        """Show add product form"""
        def on_save(product, reason):
            if self.controller.add_product(product, reason):
                self.load_products()

        form = ProductForm(self, on_save=on_save)
        form.grab_set()

    def edit_product(self):
        """Show edit product form"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Warning", "Select a product to edit")
            return

        product_id = self.tree.item(selected[0], 'values')[0]
        product = self.controller.get_product_by_id(product_id)

        if product:
            def on_save(updated_product, reason):
                if self.controller.update_product(updated_product, reason):
                    self.load_products()

            form = ProductForm(self, product=product, on_save=on_save)
            form.grab_set()

    def delete_product(self):
        """Delete selected item"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Warning", "Select a product to delete")
            return

        product_id = self.tree.item(selected[0], 'values')[0]

        if messagebox.askyesno("Confirmation", "Do you want to delete this product?"):
            if self.controller.delete_product(product_id):
                self.load_products()

    def _setup_search_sort_ui(self):
        """Add search and sorting widgets"""
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=5)

        ttk.Label(toolbar, text="Search:").pack(side=tk.LEFT, padx=2)
        self.search_entry = ttk.Entry(toolbar, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=2)

        self.search_by = ttk.Combobox(toolbar,
                                      values=['Name', 'Category',
                                              'Description', 'Code'],
                                      state='readonly',
                                      width=12)
        self.search_by.set('Name')
        self.search_by.pack(side=tk.LEFT, padx=2)

        ttk.Button(toolbar, text="Search",
                   command=self._perform_search).pack(side=tk.LEFT, padx=2)

        ttk.Label(toolbar, text="Order by:").pack(side=tk.LEFT, padx=5)
        self.sort_by = ttk.Combobox(toolbar,
                                    values=['Name', 'Price',
                                            'Stock', 'Category'],
                                    state='readonly',
                                    width=12)
        self.sort_by.set('Name')
        self.sort_by.pack(side=tk.LEFT, padx=2)

        self.sort_order = ttk.Combobox(toolbar,
                                       values=['Ascendant', 'Descendant'],
                                       state='readonly',
                                       width=12)
        self.sort_order.set('Ascendant')
        self.sort_order.pack(side=tk.LEFT, padx=2)

        ttk.Button(toolbar, text="Apply",
                   command=self._perform_sort).pack(side=tk.LEFT, padx=2)

        ttk.Button(toolbar, text="Export to CSV",
                   command=self._export_data).pack(side=tk.RIGHT, padx=5)

    def _perform_search(self):
        """Perfomr searching function"""
        search_term = self.search_entry.get()
        search_by_mapping = {
            'Name': 'name',
            'Category': 'category',
            'Description': 'description',
            'Code': 'barcode'
        }
        search_by = search_by_mapping[self.search_by.get()]

        if search_term:
            products = self.controller.search_products(search_term, search_by)
            self._display_products(products)

    def _perform_sort(self):
        """Perform sorting"""
        sort_by_mapping = {
            'Name': 'name',
            'Price': 'price',
            'Stock': 'stock',
            'Category': 'category'
        }
        sort_by = sort_by_mapping[self.sort_by.get()]
        ascending = self.sort_order.get() == 'Ascendant'

        products = self.controller.sort_products(sort_by, ascending)
        self._display_products(products)

    def _export_data(self):
        """Export data to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Save CSV file"
        )

        if filename:
            products = []
            for item in self.tree.get_children():
                product_id = self.tree.item(item, 'values')[0]
                product = self.controller.get_product_by_id(product_id)
                if product:
                    products.append(product)

            if products:
                success = self.controller.export_to_csv(products, filename)
                if success:
                    messagebox.showinfo(
                        "Success", f"Data exported to:\n{filename}")

    def _display_products(self, products):
        """Show products in Treeview"""
        self.tree.delete(*self.tree.get_children())
        for product in products:
            self.tree.insert('', tk.END, values=(
                product.id,
                product.name,
                product.category,
                f"${product.price:.2f}",
                product.stock,
                product.barcode
            ))

    def _show_movement_history(self):
        """Show window with the movement history"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Warning", "Select a product to view its stock history")
            return

        product_id = self.tree.item(selected[0], 'values')[0]
        MovementHistory(self, product_id, self.controller)
