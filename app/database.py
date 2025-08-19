"""Database connection and utilities for FoodDash."""

from decimal import Decimal, ROUND_HALF_UP
import sqlite3
from pathlib import Path
from typing import Dict, List, Any, Optional
from contextlib import contextmanager

DATABASE_PATH = Path(__file__).parent.parent / "database" / "fooddash.db"


@contextmanager
def get_db_connection():
    """Get a database connection context manager."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def get_restaurant_by_id(restaurant_id: int) -> Optional[Dict[str, Any]]:
    """Get restaurant details by ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM restaurants WHERE id = ?", (restaurant_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def get_menu_items_by_restaurant(restaurant_id: int) -> List[Dict[str, Any]]:
    """Get all menu items for a restaurant."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM menu_items WHERE restaurant_id = ? AND available = 1",
            (restaurant_id,),
        )
        return [dict(row) for row in cursor.fetchall()]


def update_restaurant_status(restaurant_id: int, status: str) -> bool:
    """
    Update restaurant status - FIXED: Now thread-safe using atomic operation.

    Args:
        restaurant_id: ID of the restaurant to update
        status: New status to set
    Returns:
        bool: True if update was successful, False if restaurant doesn't exist
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # FIX: Use atomic UPDATE operation that checks existence in one query
        # This eliminates the race condition by removing the read-then-write pattern
        cursor.execute(
            """
            UPDATE restaurants
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """,
            (status, restaurant_id),
        )

        conn.commit()

        # Check if any row was actually updated (restaurant exists)
        return cursor.rowcount > 0


def update_menu_item_inventory(menu_item_id: int, quantity_ordered: int) -> bool:
    """Update menu item inventory after an order."""
    # BUG: Another race condition
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT inventory_count FROM menu_items WHERE id = ?", (menu_item_id,)
        )
        result = cursor.fetchone()

        if not result:
            return False

        current_inventory = result[0]

        if current_inventory < quantity_ordered:
            return False

        new_inventory = current_inventory - quantity_ordered
        cursor.execute(
            "UPDATE menu_items SET inventory_count = ? WHERE id = ?",
            (new_inventory, menu_item_id),
        )
        conn.commit()
        return True


def create_order(
    user_id: int, restaurant_id: int, items: List[Dict[str, Any]]
) -> Optional[int]:
    """
    Create a new order with items - FIXED: Now calculates totals correctly.

    Args:
        user_id: ID of the user placing the order
        restaurant_id: ID of the restaurant
        items: List of items, each containing:
               - menu_item_id: ID of the menu item
               - quantity: Number of items ordered

    Returns:
        Optional[int]: Order ID if successful, None if failed
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # FIX: Calculate subtotal correctly by including quantity
        subtotal = Decimal("0.00")
        order_items_data = []  # Store processed items for later insertion

        for item in items:
            # Validate required fields
            if "menu_item_id" not in item or "quantity" not in item:
                return None

            menu_item_id = item["menu_item_id"]
            quantity = item["quantity"]

            # Validate quantity
            if quantity <= 0:
                return None

            # Get menu item details
            cursor.execute(
                "SELECT price, name, available FROM menu_items WHERE id = ?",
                (menu_item_id,),
            )
            menu_item = cursor.fetchone()

            if not menu_item or not menu_item["available"]:
                return None  # Item doesn't exist or is unavailable

            unit_price = Decimal(str(menu_item["price"]))
            item_total = unit_price * quantity

            # FIX: Add the total for this item (price * quantity) to subtotal
            subtotal += item_total

            # Store item data for later insertion
            order_items_data.append(
                {
                    "menu_item_id": menu_item_id,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "total_price": item_total,
                    "name": menu_item["name"],
                }
            )

        # Calculate tax and fees with proper decimal precision
        tax_rate = Decimal("0.08")  # 8% tax
        delivery_fee = Decimal("5.00")

        tax = (subtotal * tax_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        total = subtotal + tax + delivery_fee

        try:
            # Create the order record
            cursor.execute(
                """
                INSERT INTO orders (user_id, restaurant_id, subtotal, tax, delivery_fee, total, created_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """,
                (
                    user_id,
                    restaurant_id,
                    float(subtotal),
                    float(tax),
                    float(delivery_fee),
                    float(total),
                ),
            )

            order_id = cursor.lastrowid

            # Insert order items
            for item_data in order_items_data:
                cursor.execute(
                    """
                    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (
                        order_id,
                        item_data["menu_item_id"],
                        item_data["quantity"],
                        float(item_data["unit_price"]),
                        float(item_data["total_price"]),
                    ),
                )

            conn.commit()
            return order_id

        except sqlite3.Error:
            conn.rollback()
            # add logging here for debugging
            return None


def get_order_with_items(order_id: int) -> Optional[Dict[str, Any]]:
    """
    Get order details with all items - FIXED: Eliminates N+1 query problem.

    Now uses a single JOIN query instead of N+2 separate queries.

    Args:
        order_id: ID of the order to retrieve

    Returns:
        Optional[Dict]: Order details with items, or None if order doesn't exist
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # FIX: Use a single JOIN query to get all data at once
        cursor.execute(
            """
            SELECT 
                o.id as order_id,
                o.user_id,
                o.restaurant_id,
                o.subtotal,
                o.tax,
                o.delivery_fee,
                o.total,
                o.created_at,
                o.status,
                r.name as restaurant_name,
                r.address as restaurant_address,
                r.phone as restaurant_phone,
                u.full_name as customer_name,
                u.email as customer_email,
                u.phone as customer_phone,
                oi.id as order_item_id,
                oi.menu_item_id,
                oi.quantity,
                oi.unit_price,
                oi.total_price,
                mi.name as menu_item_name,
                mi.description as menu_item_description,
                mi.category as menu_item_category
            FROM orders o
            JOIN restaurants r ON o.restaurant_id = r.id
            JOIN users u ON o.user_id = u.id
            LEFT JOIN order_items oi ON o.id = oi.order_id
            LEFT JOIN menu_items mi ON oi.menu_item_id = mi.id
            WHERE o.id = ?
            ORDER BY oi.id
        """,
            (order_id,),
        )

        rows = cursor.fetchall()

        if not rows:
            return None

        # Process the joined results
        first_row = rows[0]

        # Build the order dictionary
        order_dict = {
            "id": first_row["order_id"],
            "user_id": first_row["user_id"],
            "restaurant_id": first_row["restaurant_id"],
            "subtotal": first_row["subtotal"],
            "tax": first_row["tax"],
            "delivery_fee": first_row["delivery_fee"],
            "total": first_row["total"],
            "created_at": first_row["created_at"],
            "status": first_row["status"],
            "restaurant_name": first_row["restaurant_name"],
            "restaurant_address": first_row["restaurant_address"],
            "restaurant_phone": first_row["restaurant_phone"],
            "customer_name": first_row["customer_name"],
            "customer_email": first_row["customer_email"],
            "customer_phone": first_row["customer_phone"],
            "items": [],
        }

        # Process items (handling case where order has no items)
        for row in rows:
            if row["order_item_id"] is not None:  # Skip if no items
                item_dict = {
                    "id": row["order_item_id"],
                    "menu_item_id": row["menu_item_id"],
                    "quantity": row["quantity"],
                    "unit_price": row["unit_price"],
                    "total_price": row["total_price"],
                    "menu_item_name": row["menu_item_name"],
                    "menu_item_description": row["menu_item_description"],
                    "menu_item_category": row["menu_item_category"],
                }
                order_dict["items"].append(item_dict)

        return order_dict


def get_multiple_orders_with_items(order_ids: List[int]) -> Dict[int, Dict[str, Any]]:
    """
    Efficiently get multiple orders with items using a single query.

    This demonstrates how to scale the solution for bulk operations.

    Args:
        order_ids: List of order IDs to retrieve

    Returns:
        Dict[int, Dict]: Dictionary mapping order_id to order details
    """
    if not order_ids:
        return {}

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Build parameterized query for multiple order IDs
        placeholders = ",".join(["?" for _ in order_ids])

        cursor.execute(
            f"""
            SELECT 
                o.id as order_id,
                o.user_id,
                o.restaurant_id,
                o.subtotal,
                o.tax,
                o.delivery_fee,
                o.total,
                o.created_at,
                o.status,
                r.name as restaurant_name,
                u.full_name as customer_name,
                oi.id as order_item_id,
                oi.menu_item_id,
                oi.quantity,
                oi.unit_price,
                oi.total_price,
                mi.name as menu_item_name,
                mi.description as menu_item_description
            FROM orders o
            JOIN restaurants r ON o.restaurant_id = r.id
            JOIN users u ON o.user_id = u.id
            LEFT JOIN order_items oi ON o.id = oi.order_id
            LEFT JOIN menu_items mi ON oi.menu_item_id = mi.id
            WHERE o.id IN ({placeholders})
            ORDER BY o.id, oi.id
        """,
            order_ids,
        )

        rows = cursor.fetchall()

        # Group results by order_id
        orders = {}
        current_order_id = None
        current_order = None

        for row in rows:
            order_id = row["order_id"]

            # New order
            if order_id != current_order_id:
                current_order_id = order_id
                current_order = {
                    "id": order_id,
                    "user_id": row["user_id"],
                    "restaurant_id": row["restaurant_id"],
                    "subtotal": row["subtotal"],
                    "tax": row["tax"],
                    "delivery_fee": row["delivery_fee"],
                    "total": row["total"],
                    "created_at": row["created_at"],
                    "status": row["status"],
                    "restaurant_name": row["restaurant_name"],
                    "customer_name": row["customer_name"],
                    "items": [],
                }
                orders[order_id] = current_order

            # Add item to current order (if exists)
            if row["order_item_id"] is not None and current_order is not None:
                item_dict = {
                    "id": row["order_item_id"],
                    "menu_item_id": row["menu_item_id"],
                    "quantity": row["quantity"],
                    "unit_price": row["unit_price"],
                    "total_price": row["total_price"],
                    "menu_item_name": row["menu_item_name"],
                    "menu_item_description": row["menu_item_description"],
                }
                current_order["items"].append(item_dict)

        return orders


def get_orders_by_restaurant_efficient(
    restaurant_id: int, limit: int = 50
) -> List[Dict[str, Any]]:
    """
    Get recent orders for a restaurant with items - demonstrates efficient batch processing.

    Args:
        restaurant_id: ID of the restaurant
        limit: Maximum number of orders to return

    Returns:
        List[Dict]: List of order dictionaries with items
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # First, get the order IDs we want (with pagination)
        cursor.execute(
            """
            SELECT id FROM orders 
            WHERE restaurant_id = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        """,
            (restaurant_id, limit),
        )

        order_ids = [row[0] for row in cursor.fetchall()]

        if not order_ids:
            return []

        # Use our efficient multi-order function
        orders_dict = get_multiple_orders_with_items(order_ids)

        # Return in the same order as the original query
        return [
            orders_dict[order_id] for order_id in order_ids if order_id in orders_dict
        ]


def get_user_order_history_efficient(
    user_id: int, page: int = 1, page_size: int = 20
) -> Dict[str, Any]:
    """
    Get paginated user order history efficiently.

    Args:
        user_id: ID of the user
        page: Page number (1-based)
        page_size: Number of orders per page

    Returns:
        Dict containing orders, pagination info, and summary stats
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Get total count for pagination
        cursor.execute("SELECT COUNT(*) FROM orders WHERE user_id = ?", (user_id,))
        total_orders = cursor.fetchone()[0]

        # Calculate pagination
        offset = (page - 1) * page_size
        total_pages = (total_orders + page_size - 1) // page_size

        # Get order IDs for this page
        cursor.execute(
            """
            SELECT id FROM orders 
            WHERE user_id = ? 
            ORDER BY created_at DESC 
            LIMIT ? OFFSET ?
        """,
            (user_id, page_size, offset),
        )

        order_ids = [row[0] for row in cursor.fetchall()]

        # Get order details efficiently
        orders = []
        if order_ids:
            orders_dict = get_multiple_orders_with_items(order_ids)
            orders = [
                orders_dict[order_id]
                for order_id in order_ids
                if order_id in orders_dict
            ]

        # Get summary statistics
        cursor.execute(
            """
            SELECT 
                COUNT(*) as total_orders,
                COALESCE(SUM(total), 0) as total_spent,
                COALESCE(AVG(total), 0) as avg_order_value
            FROM orders 
            WHERE user_id = ?
        """,
            (user_id,),
        )

        stats = cursor.fetchone()

        return {
            "orders": orders,
            "pagination": {
                "current_page": page,
                "page_size": page_size,
                "total_pages": total_pages,
                "total_orders": total_orders,
                "has_next": page < total_pages,
                "has_prev": page > 1,
            },
            "summary": {
                "total_orders": stats[0],
                "total_spent": float(stats[1]),
                "average_order_value": float(stats[2]),
            },
        }


class QueryAnalyzer:
    """Utility class to analyze and count database queries for performance testing."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.query_count = 0
        self.queries: List[tuple[str, Any]] = []

    def __enter__(self):
        self.query_count = 0
        self.queries = []
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def execute_and_count(self, cursor, query, params=None):
        """Execute a query and count it for analysis."""
        self.query_count += 1
        self.queries.append((query, params))
        if params:
            return cursor.execute(query, params)
        else:
            return cursor.execute(query)

    def get_query_count(self):
        """Get the total number of queries executed."""
        return self.query_count

    def get_queries(self):
        """Get all executed queries for analysis."""
        return self.queries
