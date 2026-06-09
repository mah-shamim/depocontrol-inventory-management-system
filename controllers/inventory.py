import sqlite3
from tkinter import messagebox
from datetime import datetime
from models.product import Product
from database.db_connection import DBConnection
import csv


class InventoryController:
    def __init__(self):
        self.db = DBConnection()

    def add_product(self, product, reason=""):
        """Add new inventory product"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    """INSERT INTO products
                    (name, description, category, price, stock, min_stock, barcode)
                    VALUES (?, ?, ?, ?, 0, ?, ?)""",
                    (product.name, product.description, product.category,
                     product.price, product.min_stock, product.barcode)
                )
                product_id = cursor.lastrowid

                if product.stock > 0:
                    cursor.execute(
                        """UPDATE products SET stock=? WHERE id=?""",
                        (product.stock, product_id)
                    )

                    cursor.execute(
                        """INSERT INTO inventory_movements
                        (product_id, type, quantity, previous_stock, new_stock, reason)
                        VALUES (?, ?, ?, ?, ?, ?)""",
                        (product_id, 'ENTRY', product.stock, 0, product.stock,
                         reason or 'Starting Stock')
                    )

                conn.commit()
                return product_id

            except sqlite3.Error as e:
                conn.rollback()
                messagebox.showerror(
                    "Error", f"Product couldn't be added: {e}")
                return None
            finally:
                conn.close()
        return None

    def update_product(self, product, reason=""):
        """Update product with movement registry"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT stock FROM products WHERE id=?", (product.id,))
                current_stock = cursor.fetchone()[0]

                quantity_diff = product.stock - current_stock

                cursor.execute(
                    """UPDATE products SET
                    name=?, description=?, category=?, price=?,
                    stock=?, min_stock=?, barcode=?
                    WHERE id=?""",
                    (product.name, product.description, product.category,
                     product.price, product.stock, product.min_stock,
                     product.barcode, product.id)
                )

                if quantity_diff != 0:
                    movement_type = 'ENTRY' if quantity_diff > 0 else 'EXIT'
                    cursor.execute(
                        """INSERT INTO inventory_movements
                        (product_id, type, quantity, previous_stock, new_stock, reason)
                        VALUES (?, ?, ?, ?, ?, ?)""",
                        (product.id, movement_type, abs(quantity_diff),
                         current_stock, product.stock, reason)
                    )

                conn.commit()
                return True
            except sqlite3.Error as e:
                conn.rollback()
                messagebox.showerror(
                    "Error", f"Product couldn't be updated: {e}")
                return False
            finally:
                conn.close()
        return False

    def delete_product(self, product_id):
        """Delete a product from inventory"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    "DELETE FROM inventory_movements WHERE product_id=?", (product_id,))

                cursor.execute(
                    "DELETE FROM products WHERE id=?", (product_id,))

                conn.commit()
                return cursor.rowcount > 0
            except sqlite3.Error as e:
                messagebox.showerror(
                    "Error", f"Product couldn't be deleted: {e}")
                return False
            finally:
                conn.close()
        return False

    def update_product_stock(self, product_id, new_quantity, reason="Inventory adjustment"):
        """Update stock and register movement"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT stock FROM products WHERE id=?", (product_id,))
                current_stock = cursor.fetchone()[0]

                quantity_diff = new_quantity - current_stock
                movement_type = 'ENTRY' if quantity_diff > 0 else 'EXIT'

                cursor.execute(
                    "UPDATE products SET stock=? WHERE id=?",
                    (new_quantity, product_id)
                )

                cursor.execute(
                    """INSERT INTO inventory_movements
                    (product_id, type, quantity, previous_stock, new_stock, reason)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (product_id, movement_type, abs(quantity_diff),
                     current_stock, new_quantity, reason)
                )

                conn.commit()
                return True

            except sqlite3.Error as e:
                conn.rollback()
                messagebox.showerror(
                    "Error", f"Error while updating inventory: {e}")
                return False
            finally:
                conn.close()
        return False

    def record_movement(self, product_id, movement_type, quantity, reason=""):
        """Register inventory movement"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT stock FROM products WHERE id=?", (product_id,))
                current_stock = cursor.fetchone()[0]

                if movement_type == 'ENTRY':
                    new_stock = current_stock + quantity
                else:
                    new_stock = current_stock - quantity
                    if new_stock < 0:
                        raise ValueError("Stock no puede ser negativo")

                cursor.execute(
                    """INSERT INTO inventory_movements
                    (product_id, type, quantity, previous_stock, new_stock, reason)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (product_id, movement_type, quantity,
                     current_stock, new_stock, reason)
                )

                cursor.execute(
                    "UPDATE products SET stock=? WHERE id=?",
                    (new_stock, product_id)
                )

                conn.commit()
                return True

            except (sqlite3.Error, ValueError) as e:
                conn.rollback()
                messagebox.showerror(
                    "Error", f"Error while recording movement: {e}")
                return False
            finally:
                conn.close()
        return False

    def record_inventory_movement(self, product_id, movement_type, quantity, reason):
        """Registrer inventory movement"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT stock FROM products WHERE id=?", (product_id,))
                current_stock = cursor.fetchone()[0]

                new_stock = current_stock + \
                    quantity if movement_type == 'ENTRY' else current_stock - quantity

                cursor.execute(
                    """INSERT INTO inventory_movements
                    (product_id, type, quantity, previous_stock, new_stock, reason)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (product_id, movement_type, quantity,
                     current_stock, new_stock, reason)
                )

                cursor.execute(
                    "UPDATE products SET stock=? WHERE id=?",
                    (new_stock, product_id)
                )

                conn.commit()
                return True

            except sqlite3.Error as e:
                conn.rollback()
                messagebox.showerror(
                    "Error", f"Error while registering movement: {e}")
                return False
            finally:
                conn.close()
        return False

    def get_movements_by_product(self, product_id):
        """Obtain a product's movement history"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    """SELECT * FROM inventory_movements
                    WHERE product_id=?
                    ORDER BY date DESC""",
                    (product_id,)
                )
                return cursor.fetchall()
            except sqlite3.Error as e:
                messagebox.showerror(
                    "Error", f"Error while obtaining movements: {e}")
                return []
            finally:
                conn.close()
        return []

    def get_product_by_id(self, product_id):
        """Get a product by its ID"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM products WHERE id=?", (product_id,))
                row = cursor.fetchone()

                if row:
                    return Product(
                        id=row[0], name=row[1], description=row[2],
                        category=row[3], price=row[4], stock=row[5],
                        min_stock=row[6], barcode=row[7], created_at=row[8]
                    )
                return None
            except sqlite3.Error as e:
                messagebox.showerror(
                    "Error", f"Product couldn't be obtained: {e}")
                return None
            finally:
                conn.close()
        return None

    def get_all_products(self):
        """Get all product data"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM products ORDER BY name")
                rows = cursor.fetchall()

                products = []
                for row in rows:
                    products.append(Product(
                        id=row[0], name=row[1], description=row[2],
                        category=row[3], price=row[4], stock=row[5],
                        min_stock=row[6], barcode=row[7], created_at=row[8]
                    ))
                return products
            except sqlite3.Error as e:
                messagebox.showerror(
                    "Error", f"Products couldn't be obtained: {e}")
                return []
            finally:
                conn.close()
        return []

    def get_low_stock_products(self, threshold=5):
        """Obtain low stock products"""
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM products WHERE stock <= ? ORDER BY stock",
                    (threshold,)
                )
                rows = cursor.fetchall()

                products = []
                for row in rows:
                    products.append(Product(
                        id=row[0], name=row[1], description=row[2],
                        category=row[3], price=row[4], stock=row[5],
                        min_stock=row[6], barcode=row[7], created_at=row[8]
                    ))
                return products
            except sqlite3.Error as e:
                messagebox.showerror(
                    "Error", f"Products couldn't be obtained: {e}")
                return []
            finally:
                conn.close()
        return []

    def search_products(self, search_term, search_by='name'):
        """Search products"""
        valid_columns = ['name', 'category', 'description', 'barcode']
        if search_by not in valid_columns:
            raise ValueError(f"Unsupported search: {search_by}")

        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = f"SELECT * FROM products WHERE {search_by} LIKE ? ORDER BY name"
                cursor.execute(query, (f'%{search_term}%',))
                return self._rows_to_products(cursor.fetchall())
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Search failed: {e}")
            finally:
                conn.close()
        return []

    def sort_products(self, sort_by='name', ascending=True):
        """Sort products"""
        valid_columns = ['name', 'price', 'stock', 'category']
        if sort_by not in valid_columns:
            sort_by = 'name'

        order = 'ASC' if ascending else 'DESC'
        conn = self.db.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    f"SELECT * FROM products ORDER BY {sort_by} {order}")
                return self._rows_to_products(cursor.fetchall())
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Error while sorting: {e}")
            finally:
                conn.close()
        return []

    def _rows_to_products(self, rows):
        """Convert DB rows to Product objects"""
        products = []
        for row in rows:
            try:
                created_at = datetime.fromisoformat(row[8]) if row[8] else None
            except (ValueError, TypeError):
                created_at = None

            products.append(Product(
                id=row[0], name=row[1], description=row[2],
                category=row[3], price=row[4], stock=row[5],
                min_stock=row[6], barcode=row[7], created_at=created_at
            ))
        return products

    def export_to_csv(self, products, filename='inventory_export.csv'):
        """Export products to CSV"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'id',
                    'name',
                    'description',
                    'category',
                    'price',
                    'stock',
                    'min_stock',
                    'barcode',
                    'created_at'
                ]

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for product in products:
                    row_data = {field: product.to_dict().get(field, '')
                                for field in fieldnames}
                    writer.writerow(row_data)

            return True
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
            return False

    def export_movement_history(self, product_id, filename):
        """Export movement history to csv"""
        try:
            movements = self.get_movements_by_product(product_id)
            product = self.get_product_by_id(product_id)

            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'product_id',
                    'product_name',
                    'movement_date',
                    'movement_type',
                    'quantity',
                    'previous_stock',
                    'new_stock',
                    'reason'
                ]

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for mov in movements:
                    writer.writerow({
                        'product_id': product_id,
                        'product_name': product.name if product else 'N/A',
                        'movement_date': mov[7],
                        'movement_type': mov[2],
                        'quantity': mov[3],
                        'previous_stock': mov[4],
                        'new_stock': mov[5],
                        'reason': mov[6]
                    })

            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar historial: {e}")
            return False

    def export_to_excel(self, product_id, filename):
        from openpyxl import Workbook
        try:
            movements = self.get_movements_by_product(product_id)

            wb = Workbook()
            ws = wb.active
            ws.title = "Inventory History"

            headers = ["Date", "Type", "Quantity", "Previous Stock",
                       "New Stock", "Reason"]
            ws.append(headers)

            for mov in movements:
                ws.append([
                    mov[7],  # date
                    mov[2],  # type
                    mov[3],  # quantity
                    mov[4],  # previous stock
                    mov[5],  # new stock
                    mov[6]   # reason
                ])

            wb.save(filename)
            return True
        except Exception as e:
            messagebox.showerror(
                "Error", f"Error while exporting to Excel: {e}")
            return False
