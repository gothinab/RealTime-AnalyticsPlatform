from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import enum


class ProductCategory(enum.StrEnum):
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    BOOKS = "books"
    HOME = "home"


class PaymentMethod(enum.StrEnum):
    CARD = "card"
    SBP = "sbp"


class OrderStatus(enum.StrEnum):
    CREATED = "created"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass(frozen=True, slots=True)
class Product:
    product_id: int
    name: str
    category: ProductCategory
    price: float

    def __post_init__(self) -> None:
        if self.price < 0:
            raise ValueError("Product price cannot be negative")


@dataclass(frozen=True, slots=True)
class Customer:
    customer_id: int
    customer_email: str
    name: str
    city: str


@dataclass(frozen=True, slots=True)
class Order:
    order_id: int
    timestamp: datetime
    customer_id: int
    product_id: int
    quantity: int
    unit_price: float
    payment_method: PaymentMethod
    status: OrderStatus
    is_anomaly: bool = False

    total_amount: float = field(init=False)

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Order quantity must be greater than zero")

        if self.unit_price < 0:
            raise ValueError("Unit price cannot be negative")

        object.__setattr__(
            self,
            "total_amount",
            self.quantity * self.unit_price,
        )
