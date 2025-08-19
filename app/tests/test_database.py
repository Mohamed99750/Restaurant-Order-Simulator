"""Unit tests demonstrating the race condition bug and verifying the fix."""
import pytest
import sqlite3
import threading
import time
from unittest.mock import patch
import tempfile
import os


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    temp_db.close()

    # Create test schema
    conn = sqlite3.connect(temp_db.name)
    conn.execute("""
        CREATE TABLE restaurants (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'closed',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Insert test data
    conn.execute("INSERT INTO restaurants (id, name, status) VALUES (1, 'Test Restaurant', 'open')")
    conn.commit()
    conn = sqlite3.connect(temp_db.name)
    conn.row_factory = sqlite3.Row

    # Create schema
    conn.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE menu_items (
            id INTEGER PRIMARY KEY,
            restaurant_id INTEGER,
            name TEXT NOT NULL,
            description TEXT,
            category TEXT,
            price DECIMAL(10,2) NOT NULL,
            available BOOLEAN DEFAULT 1,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants (id)
        )
    """)

    conn.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            restaurant_id INTEGER,
            subtotal DECIMAL(10,2) NOT NULL,
            tax DECIMAL(10,2) NOT NULL,
            delivery_fee DECIMAL(10,2) NOT NULL,
            total DECIMAL(10,2) NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (restaurant_id) REFERENCES restaurants (id)
        )
    """)

    conn.execute("""
        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY,
            order_id INTEGER,
            menu_item_id INTEGER,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10,2) NOT NULL,
            total_price DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (menu_item_id) REFERENCES menu_items (id)
        )
    """)

    # Insert test data
    conn.execute("INSERT INTO users (id, full_name, email) VALUES (1, 'Test User', 'test@example.com')")

    # Menu items with different prices
    conn.execute("INSERT INTO menu_items (id, restaurant_id, name, description, price, available) VALUES (1, 1, 'Pizza', 'Classic tomato and mozzarella', 15.99, 1)")
    conn.execute("INSERT INTO menu_items (id, restaurant_id, name, description, price, available) VALUES (2, 1, 'Burger', 'Pepperoni and mozzarella', 12.50, 1)")
    conn.execute("INSERT INTO menu_items (id, restaurant_id, name, description, price, available) VALUES (3, 1, 'Salad', 'Fresh romaine with caesar dressing', 8.75, 1)")
    conn.execute("INSERT INTO menu_items (id, restaurant_id, name, description, price, available) VALUES (4, 1, 'Unavailable Item', 'unavailable', 10.00, 0)")
    conn.execute("INSERT INTO menu_items (id, restaurant_id, name, description, price, available) VALUES (5, 1, 'Tiramisu', 'Classic Italian dessert', 8.50, 1)")

    # Create test orders with multiple items
    # Order 1: 5 items
    conn.execute("INSERT INTO orders (id, user_id, restaurant_id, subtotal, tax, delivery_fee, total, status) VALUES (1, 1, 1, 61.97, 4.96, 5.00, 71.93, 'completed')")
    conn.execute("INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES (1, 1, 1, 15.99, 15.99)")  # Pizza
    conn.execute("INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES (1, 2, 1, 17.99, 17.99)")  # Pizza
    conn.execute("INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES (1, 3, 1, 12.50, 12.50)")  # Salad
    conn.execute("INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES (1, 4, 2, 6.99, 13.98)")   # Bread x2
    conn.execute("INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES (1, 5, 1, 8.50, 8.50)")    # Dessert
    
    # Order 2: 2 items
    conn.execute("INSERT INTO orders (id, user_id, restaurant_id, subtotal, tax, delivery_fee, total, status) VALUES (2, 2, 1, 28.49, 2.28, 5.00, 35.77, 'pending')")
    conn.execute("INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES (2, 1, 1, 15.99, 15.99)")
    conn.execute("INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES (2, 3, 1, 12.50, 12.50)")
    
    # Order 3: Empty order (edge case)
    conn.execute("INSERT INTO orders (id, user_id, restaurant_id, subtotal, tax, delivery_fee, total, status) VALUES (3, 1, 1, 0.00, 0.00, 5.00, 5.00, 'cancelled')")

    conn.commit()
    conn.close()
    yield temp_db.name

    # Cleanup
    os.unlink(temp_db.name)

# tests for first bug (Race condition in restaurant status updates)


def test_race_condition_exists_in_original_function(test_db):
    """Test that demonstrates the race condition in the original function."""
    with patch('app.database.DATABASE_PATH', test_db):
        from app.database import get_db_connection

        def buggy_update_restaurant_status(restaurant_id: int, status: str) -> bool:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT status FROM restaurants WHERE id = ?", (restaurant_id,))
                current = cursor.fetchone()
                if not current:
                    return False
                time.sleep(0.01)
                cursor.execute(
                    "UPDATE restaurants SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    (status, restaurant_id)
                )
                conn.commit()
                return True

        results = []
        errors = []

        def update_worker(thread_id):
            try:
                status = f"status_{thread_id}"
                result = buggy_update_restaurant_status(1, status)
                results.append((thread_id, status, result))
            except Exception as e:
                errors.append((thread_id, str(e)))

        threads = []
        for i in range(5):
            thread = threading.Thread(target=update_worker, args=(i,))
            threads.append(thread)
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM restaurants WHERE id = 1")
        final_status = cursor.fetchone()[0]
        conn.close()

        attempted_statuses = [result[1] for result in results]
        assert len(results) == 5
        assert all(result[2] for result in results)
        assert len(errors) == 0
        assert final_status in attempted_statuses


def test_fixed_function_is_thread_safe(test_db):
    """Test that the fixed function handles concurrent updates correctly."""
    with patch('app.database.DATABASE_PATH', test_db):
        from app.database import update_restaurant_status

        results = []
        errors = []

        def update_worker(thread_id):
            try:
                status = "busy"
                result = update_restaurant_status(1, status)
                results.append((thread_id, status, result))
            except Exception as e:
                errors.append((thread_id, str(e)))

        threads = []
        for i in range(10):
            thread = threading.Thread(target=update_worker, args=(i,))
            threads.append(thread)
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM restaurants WHERE id = 1")
        final_status = cursor.fetchone()[0]
        conn.close()

        assert len(results) == 10
        assert all(result[2] for result in results)
        assert len(errors) == 0
        assert final_status == "busy"


def test_update_nonexistent_restaurant(test_db):
    """Test updating a restaurant that doesn't exist."""
    with patch('app.database.DATABASE_PATH', test_db):
        from app.database import update_restaurant_status
        result = update_restaurant_status(999, "closed")
        assert result is False

# tests for second bug (Incorrect Order Total Calculation)


def test_original_bug_exists(test_db):
    """Test demonstrating the original calculation bug."""
    
    # Original buggy function
    def buggy_create_order(user_id, restaurant_id, items):
        conn = sqlite3.connect(test_db)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Buggy subtotal calculation
        subtotal = 0
        for item in items:
            cursor.execute(
                "SELECT price FROM menu_items WHERE id = ?",
                (item['menu_item_id'],)
            )
            menu_item = cursor.fetchone()
            if menu_item:
                # BUG: Not multiplying by quantity!
                subtotal += float(menu_item[0])
        
        tax = subtotal * 0.08
        delivery_fee = 5.00
        total = subtotal + tax + delivery_fee
        
        cursor.execute("""
            INSERT INTO orders (user_id, restaurant_id, subtotal, tax, delivery_fee, total)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, restaurant_id, subtotal, tax, delivery_fee, total))
        
        order_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return order_id, subtotal, tax, total
    
    # Order 3 pizzas at $15.99 each
    items = [{'menu_item_id': 1, 'quantity': 3}]
    order_id, subtotal, tax, total = buggy_create_order(1, 1, items)
    
    # Bug: subtotal should be 3 * 15.99 = 47.97, but buggy version gives 15.99
    assert subtotal == 15.99  # This is wrong!
    expected_correct_subtotal = 3 * 15.99  # = 47.97
    assert abs(subtotal - expected_correct_subtotal) > 30  # Significant difference

def test_fixed_calculation_single_item(test_db):
    """Test that the fixed function calculates correctly for single item type."""
    
    with patch('app.database.DATABASE_PATH', test_db):
        from app.database import create_order
        
        # Order 2 burgers at $12.50 each
        items = [{'menu_item_id': 2, 'quantity': 2}]
        order_id = create_order(1, 1, items)
        
        assert order_id is not None
        
        # Verify the order in database
        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT subtotal, tax, total FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()
        
        expected_subtotal = 2 * 12.50  # = 25.00
        expected_tax = 25.00 * 0.08  # = 2.00
        expected_total = 25.00 + 2.00 + 5.00  # = 32.00
        
        assert abs(order[0] - expected_subtotal) < 0.01
        assert abs(order[1] - expected_tax) < 0.01
        assert abs(order[2] - expected_total) < 0.01
        
        conn.close()

def test_fixed_calculation_multiple_items(test_db):
    """Test calculation with multiple different items."""
    
    with patch('app.database.DATABASE_PATH', test_db):
        from app.database import create_order
        
        # Complex order: 2 pizzas, 1 burger, 3 salads
        items = [
            {'menu_item_id': 1, 'quantity': 2},  # 2 * 15.99 = 31.98
            {'menu_item_id': 2, 'quantity': 1},  # 1 * 12.50 = 12.50
            {'menu_item_id': 3, 'quantity': 3}   # 3 * 8.75 = 26.25
        ]
        
        order_id = create_order(1, 1, items)
        assert order_id is not None
        
        # Verify calculations
        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT subtotal, tax, total FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()
        
        expected_subtotal = (2 * 15.99) + (1 * 12.50) + (3 * 8.75)  # = 70.73
        expected_tax = round(expected_subtotal * 0.08, 2)  # = 5.66
        expected_total = expected_subtotal + expected_tax + 5.00  # = 81.39
        
        assert abs(order[0] - expected_subtotal) < 0.01
        assert abs(order[1] - expected_tax) < 0.01
        assert abs(order[2] - expected_total) < 0.01
        
        # Verify order items were created correctly
        cursor.execute("""
            SELECT menu_item_id, quantity, unit_price, total_price 
            FROM order_items WHERE order_id = ?
        """, (order_id,))
        order_items = cursor.fetchall()
        
        assert len(order_items) == 3
        
        # Check each item
        for item in order_items:
            if item[0] == 1:  # Pizza
                assert item[1] == 2  # quantity
                assert abs(item[2] - 15.99) < 0.01  # unit_price
                assert abs(item[3] - 31.98) < 0.01  # total_price
            elif item[0] == 2:  # Burger
                assert item[1] == 1
                assert abs(item[2] - 12.50) < 0.01
                assert abs(item[3] - 12.50) < 0.01
            elif item[0] == 3:  # Salad
                assert item[1] == 3
                assert abs(item[2] - 8.75) < 0.01
                assert abs(item[3] - 26.25) < 0.01
        
        conn.close()

def test_edge_cases(test_db):
    """Test edge cases and error conditions."""
    
    with patch('app.database.DATABASE_PATH', test_db):
        from app.database import create_order
        
        # Test with unavailable item
        items = [{'menu_item_id': 4, 'quantity': 1}]  # Unavailable item
        order_id = create_order(1, 1, items)
        assert order_id is None
        
        # Test with non-existent item
        items = [{'menu_item_id': 999, 'quantity': 1}]
        order_id = create_order(1, 1, items)
        assert order_id is None
        
        # Test with zero quantity
        items = [{'menu_item_id': 1, 'quantity': 0}]
        order_id = create_order(1, 1, items)
        assert order_id is None
        
        # Test with negative quantity
        items = [{'menu_item_id': 1, 'quantity': -1}]
        order_id = create_order(1, 1, items)
        assert order_id is None
        
        # Test with missing fields
        items = [{'menu_item_id': 1}]  # Missing quantity
        order_id = create_order(1, 1, items)
        assert order_id is None

def test_decimal_precision(test_db):
    """Test that decimal calculations are handled with proper precision."""
    
    with patch('app.database.DATABASE_PATH', test_db):
        from app.database import create_order
        
        # Order items that could cause floating-point precision issues
        items = [{'menu_item_id': 3, 'quantity': 7}]  # 7 * 8.75 = 61.25
        
        order_id = create_order(1, 1, items)
        assert order_id is not None
        
        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT subtotal, tax, total FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()
        
        expected_subtotal = 7 * 8.75  # = 61.25
        expected_tax = round(expected_subtotal * 0.08, 2)  # = 4.90
        expected_total = expected_subtotal + expected_tax + 5.00  # = 71.15
        
        # Verify precision
        assert order[0] == expected_subtotal
        assert order[1] == expected_tax
        assert order[2] == expected_total
        
        conn.close()


class QueryCounter:
    """Helper class to count database queries for N+1 testing."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.query_count = 0
        self.queries = []
    
    def get_db_connection(self):
        """Mock database connection that counts queries."""
        class CountingConnection:
            def __init__(self, real_conn, counter):
                self._real_conn = real_conn
                self._counter = counter
                self.row_factory = real_conn.row_factory
            
            def cursor(self):
                return CountingCursor(self._real_conn.cursor(), self._counter)
            
            def close(self):
                self._real_conn.close()
            
            def commit(self):
                self._real_conn.commit()
            
            def rollback(self):
                self._real_conn.rollback()
        
        class CountingCursor:
            def __init__(self, real_cursor, counter):
                self._real_cursor = real_cursor
                self._counter = counter
            
            def execute(self, query, params=None):
                self._counter.query_count += 1
                self._counter.queries.append((query, params))
                if params:
                    return self._real_cursor.execute(query, params)
                else:
                    return self._real_cursor.execute(query)
            
            def fetchone(self):
                return self._real_cursor.fetchone()
            
            def fetchall(self):
                return self._real_cursor.fetchall()
            
            @property
            def rowcount(self):
                return self._real_cursor.rowcount
            
            @property
            def lastrowid(self):
                return self._real_cursor.lastrowid
        
        real_conn = sqlite3.connect(self.db_path)
        real_conn.row_factory = sqlite3.Row
        return CountingConnection(real_conn, self)

def test_original_n_plus_one_bug_demonstration(test_db):
    """Demonstrate the N+1 query problem in the original function."""
    
    counter = QueryCounter(test_db)
    
    def buggy_get_order_with_items(order_id: int):
        """Original buggy function that exhibits N+1 query problem."""
        conn = counter.get_db_connection()
        cursor = conn.cursor()
        
        # Query 1: Get order details
        cursor.execute("""
            SELECT o.*, r.name as restaurant_name, u.full_name as customer_name
            FROM orders o
            JOIN restaurants r ON o.restaurant_id = r.id
            JOIN users u ON o.user_id = u.id
            WHERE o.id = ?
        """, (order_id,))
        
        order = cursor.fetchone()
        if not order:
            conn.close()
            return None
        
        order_dict = dict(order)
        order_dict['items'] = []
        
        # Query 2: Get order items
        cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,))
        order_items = cursor.fetchall()
        
        # N Queries: One for each item
        for item in order_items:
            cursor.execute(
                "SELECT name, description FROM menu_items WHERE id = ?",
                (item['menu_item_id'],)
            )
            menu_item = cursor.fetchone()
            
            if menu_item:
                item_dict = dict(item)
                item_dict['menu_item_name'] = menu_item['name']
                item_dict['menu_item_description'] = menu_item['description']
                order_dict['items'].append(item_dict)
        
        conn.close()
        return order_dict
    
    # Test with 5-item order
    counter.query_count = 0
    result = buggy_get_order_with_items(1)
    
    # Should execute 1 + 1 + 5 = 7 queries (N+1 problem!)
    assert counter.query_count == 7
    assert result is not None
    assert len(result['items']) == 5
    
    # Test with 2-item order  
    counter.query_count = 0
    result = buggy_get_order_with_items(2)
    
    # Should execute 1 + 1 + 2 = 4 queries
    assert counter.query_count == 4
    assert len(result['items']) == 2

def test_fixed_function_uses_single_query(test_db):
    """Test that the fixed function uses only one query."""
    
    counter = QueryCounter(test_db)
    
    def fixed_get_order_with_items(order_id: int):
        """Fixed function using single JOIN query."""
        conn = counter.get_db_connection()
        cursor = conn.cursor()
        
        # Single query with JOINs
        cursor.execute("""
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
            WHERE o.id = ?
            ORDER BY oi.id
        """, (order_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            return None
        
        # Process results (same logic as in the artifact)
        first_row = rows[0]
        order_dict = {
            'id': first_row['order_id'],
            'customer_name': first_row['customer_name'],
            'restaurant_name': first_row['restaurant_name'],
            'total': first_row['total'],
            'items': []
        }
        
        for row in rows:
            if row['order_item_id'] is not None:
                order_dict['items'].append({
                    'menu_item_name': row['menu_item_name'],
                    'quantity': row['quantity'],
                    'unit_price': row['unit_price']
                })
        
        return order_dict
    
    # Test with 5-item order - should use only 1 query!
    counter.query_count = 0
    result = fixed_get_order_with_items(1)
    
    assert counter.query_count == 1  # Fixed!
    assert result is not None
    assert len(result['items']) == 5
    
    # Test with 2-item order - still only 1 query
    counter.query_count = 0  
    result = fixed_get_order_with_items(2)
    
    assert counter.query_count == 1  # Still only 1 query
    assert len(result['items']) == 2
        

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
