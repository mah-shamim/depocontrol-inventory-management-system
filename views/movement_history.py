import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime


class MovementHistory(tk.Toplevel):
    def __init__(self, parent, product_id, controller):
        super().__init__(parent)
        self.controller = controller
        self.product_id = product_id

        self.title(f"Movement History - Product {product_id}")
        self.geometry("800x400")

        self.create_widgets()
        self.load_movements()

        self._setup_export_button()

    def create_widgets(self):
        """Create UI elements"""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('id', 'date', 'type', 'quantity',
                   'previous', 'new', 'reason')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='headings')

        self.tree.heading('id', text='ID')
        self.tree.heading('date', text='Date')
        self.tree.heading('type', text='Type')
        self.tree.heading('quantity', text='Quantity')
        self.tree.heading('previous', text='Previous Stock')
        self.tree.heading('new', text='New Stock')
        self.tree.heading('reason', text='Motive')

        self.tree.column('id', width=50, anchor=tk.CENTER)
        self.tree.column('date', width=120)
        self.tree.column('type', width=80, anchor=tk.CENTER)
        self.tree.column('quantity', width=80, anchor=tk.CENTER)
        self.tree.column('previous', width=100, anchor=tk.CENTER)
        self.tree.column('new', width=100, anchor=tk.CENTER)
        self.tree.column('reason', width=250)

        scrollbar = ttk.Scrollbar(
            main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_movements(self):
        """Load movements to the Treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        movements = self.controller.get_movements_by_product(self.product_id)
        for mov in movements:
            self.tree.insert('', tk.END, values=(
                mov[0],
                datetime.strptime(
                    mov[7], '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y %H:%M'),
                mov[2],
                f"+{mov[3]}" if mov[2] == 'ENTRY' else f"-{mov[3]}",
                mov[4],
                mov[5],
                mov[6]
            ))

    def _setup_export_button(self):
        """Add export"""
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(
            button_frame,
            text="Export to CSV",
            command=self._export_history
        ).pack(side=tk.RIGHT, padx=5)

    def _export_history(self):
        filetypes = [
            ("CSV Files", "*.csv"),
            ("Excel Files", "*.xlsx"),
            ("All Files", "*.*")
        ]

        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=filetypes,
            title="Save movement history"
        )

        if filename:
            if filename.endswith('.csv'):
                success = self.controller.export_movement_history(
                    self.product_id, filename)
            else:
                success = self.controller.export_to_excel(
                    self.product_id, filename)

            if success:
                messagebox.showinfo(
                    "Success",
                    f"History exported to:\n{filename}"
                )
