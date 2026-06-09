from dataclasses import dataclass
from datetime import datetime


@dataclass
class Product:
    id: int = None
    name: str = ""
    description: str = ""
    category: str = ""
    price: float = 0.0
    stock: int = 0
    min_stock: int = 0
    barcode: str = ""
    created_at: datetime = None

    def to_dict(self):
        """Convert dict to CSV"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'price': self.price,
            'stock': self.stock,
            'min_stock': self.min_stock,
            'barcode': self.barcode,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else str(self.created_at)
        }
