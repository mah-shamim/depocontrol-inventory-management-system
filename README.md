![DepoControl - Inventory Management System](https://www.codester.com/static/uploads/items/000/057/57435/preview-xl.jpg)

# DepoControl - Inventory Management System

##### A desktop application built with Python and Tkinter for store inventory management

## Description

A complete inventory management solution for small/medium retail businesses featuring:

- Product CRUD operations
- Real-time stock tracking
- Inventory movement logging

Built with **SQLite** for local data storage and **Tkinter** for intuitive UI.

## Key Features

### Product Management

- Add/edit/delete products
- Barcode support
- Category organization
- Price and stock tracking

### Inventory Control

- Stock entry/exit recording
- Movement history with timestamps
- Automatic stock level updates

### Reporting

- Low stock warnings
- Product list export (CSV)
- Inventory snapshot

## Installation

### Prerequisites

- Python 3.8+
- pip package manager
- openpyxl
- pathlib

### Setup Instructions

1. **Download repository**

2. **(Optional) Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

   and install openpyxl:

   ```bash
   pip install openpyxl
   ```

3. **Run application**

   ```bash
   python main.py
   ```

## Project Structure

```yaml
depocontroler/
├── controllers/                 # Business logic
│   └── inventory.py             # Inventory operations
├── database/                    # Data persistence
│   └── db_connection.py         # Database config
├── models/                      # Data models
│   ├── product.py               # Product class
│   └── inventory_movement.py    # Inventory movement class
├── views/                       # User interface
│   ├── main_view.py             # Main window
│   ├── movement_history.py      # Movement history window
│   └── product_form.py          # Product form
├── main.py                      # Entry point
└── doc_en.md                    # Documentation
```
