"""Pydantic models for FoodDash API."""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY = "ready"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class RestaurantStatus(str, Enum):
    ACCEPTING_ORDERS = "accepting_orders"
    BUSY = "busy"
    CLOSING_SOON = "closing_soon"
    CLOSED = "closed"

class MenuItem(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    category: str
    available: bool = True
    inventory_count: int

class Restaurant(BaseModel):
    id: int
    name: str
    address: str
    phone: Optional[str]
    status: RestaurantStatus
    cuisine_type: Optional[str]

class OrderItemCreate(BaseModel):
    menu_item_id: int
    quantity: int = Field(gt=0)
    special_instructions: Optional[str] = None

class OrderCreate(BaseModel):
    user_id: int
    restaurant_id: int
    items: List[OrderItemCreate]

class OrderItem(BaseModel):
    id: int
    menu_item_id: int
    quantity: int
    unit_price: float
    total_price: float
    menu_item_name: Optional[str] = None
    menu_item_description: Optional[str] = None
    special_instructions: Optional[str] = None

class Order(BaseModel):
    id: int
    user_id: int
    restaurant_id: int
    restaurant_name: Optional[str] = None
    customer_name: Optional[str] = None
    status: OrderStatus
    subtotal: float
    tax: float
    delivery_fee: float
    total: float
    items: List[OrderItem] = []
    created_at: datetime
    updated_at: datetime

class RestaurantStatusUpdate(BaseModel):
    restaurant_id: int
    status: RestaurantStatus
    estimated_prep_time: Optional[int] = None

class EventData(BaseModel):
    event_type: str
    timestamp: datetime
    data: dict