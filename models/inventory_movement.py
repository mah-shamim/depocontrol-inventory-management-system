from dataclasses import dataclass
from datetime import datetime


@dataclass
class InventoryMovement:
    id: int = None
    product_id: int = None
    movement_type: str = None
    quantity: int = 0
    previous_stock: int = 0
    new_stock: int = 0
    reason: str = ""
    date: datetime = None