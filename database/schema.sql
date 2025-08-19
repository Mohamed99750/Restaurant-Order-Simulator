-- FoodDash Database Schema
-- SQLite database for the food delivery order processing system

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Restaurants table
CREATE TABLE IF NOT EXISTS restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    phone VARCHAR(20),
    status VARCHAR(50) DEFAULT 'accepting_orders',
    cuisine_type VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Menu items table
CREATE TABLE IF NOT EXISTS menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    category VARCHAR(100),
    available BOOLEAN DEFAULT 1,
    inventory_count INTEGER DEFAULT 100,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
);

-- Orders table
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    subtotal DECIMAL(10, 2) NOT NULL DEFAULT 0,
    tax DECIMAL(10, 2) NOT NULL DEFAULT 0,
    delivery_fee DECIMAL(10, 2) NOT NULL DEFAULT 5.00,
    total DECIMAL(10, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
);

-- Order items table
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    menu_item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    special_instructions TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
);

-- Drivers table
CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    vehicle_type VARCHAR(50),
    status VARCHAR(50) DEFAULT 'available',
    current_latitude DECIMAL(10, 8),
    current_longitude DECIMAL(11, 8),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_restaurant_id ON orders(restaurant_id);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_menu_items_restaurant_id ON menu_items(restaurant_id);

-- Insert sample data

-- Sample users
INSERT INTO users (username, email, full_name, phone) VALUES
('john_doe', 'john@example.com', 'John Doe', '555-0101'),
('jane_smith', 'jane@example.com', 'Jane Smith', '555-0102'),
('bob_wilson', 'bob@example.com', 'Bob Wilson', '555-0103'),
('alice_johnson', 'alice@example.com', 'Alice Johnson', '555-0104'),
('charlie_brown', 'charlie@example.com', 'Charlie Brown', '555-0105');

-- Sample restaurants
INSERT INTO restaurants (id, name, address, phone, cuisine_type, status) VALUES
(101, 'Pizza Palace', '123 Main St, San Francisco, CA', '555-1001', 'Italian', 'accepting_orders'),
(102, 'Burger Haven', '456 Oak Ave, San Francisco, CA', '555-1002', 'American', 'accepting_orders'),
(103, 'Sushi Master', '789 Pine St, San Francisco, CA', '555-1003', 'Japanese', 'accepting_orders'),
(104, 'Taco Express', '321 Elm St, San Francisco, CA', '555-1004', 'Mexican', 'accepting_orders'),
(105, 'Mediterranean Delights', '654 Market St, San Francisco, CA', '555-1005', 'Mediterranean', 'accepting_orders');

-- Sample menu items for Pizza Palace
INSERT INTO menu_items (restaurant_id, name, description, price, category, inventory_count) VALUES
(101, 'Pepperoni Pizza', 'Classic pepperoni with mozzarella cheese', 18.99, 'Pizza', 50),
(101, 'Margherita Pizza', 'Fresh tomatoes, mozzarella, and basil', 16.99, 'Pizza', 50),
(101, 'Cheese Pizza', 'Simple and delicious cheese pizza', 14.99, 'Pizza', 50),
(101, 'Veggie Pizza', 'Loaded with fresh vegetables', 17.99, 'Pizza', 50),
(101, 'Hawaiian Pizza', 'Ham and pineapple', 19.99, 'Pizza', 30),
(101, 'Garlic Bread', 'Freshly baked with garlic butter', 6.99, 'Appetizer', 100),
(101, 'Caesar Salad', 'Crisp romaine with caesar dressing', 8.99, 'Salad', 40);

-- Sample menu items for Burger Haven
INSERT INTO menu_items (restaurant_id, name, description, price, category, inventory_count) VALUES
(102, 'Classic Burger', 'Beef patty with lettuce, tomato, onion', 12.99, 'Burger', 60),
(102, 'Cheeseburger', 'Classic burger with American cheese', 13.99, 'Burger', 60),
(102, 'Bacon Burger', 'Burger topped with crispy bacon', 15.99, 'Burger', 40),
(102, 'Veggie Burger', 'House-made veggie patty', 11.99, 'Burger', 30),
(102, 'Fries', 'Crispy golden fries', 4.99, 'Side', 100),
(102, 'Onion Rings', 'Beer-battered onion rings', 5.99, 'Side', 80),
(102, 'Milkshake', 'Thick and creamy, vanilla or chocolate', 6.99, 'Beverage', 50);

-- Sample menu items for Sushi Master
INSERT INTO menu_items (restaurant_id, name, description, price, category, inventory_count) VALUES
(103, 'California Roll', 'Crab, avocado, cucumber', 8.99, 'Roll', 70),
(103, 'Salmon Sashimi', '6 pieces of fresh salmon', 12.99, 'Sashimi', 40),
(103, 'Tuna Roll', 'Fresh tuna with rice', 10.99, 'Roll', 50),
(103, 'Tempura Roll', 'Shrimp tempura with avocado', 13.99, 'Roll', 45),
(103, 'Miso Soup', 'Traditional soybean soup', 3.99, 'Soup', 100),
(103, 'Edamame', 'Steamed soybeans with sea salt', 5.99, 'Appetizer', 80),
(103, 'Green Tea', 'Hot green tea', 2.99, 'Beverage', 200);

-- Sample menu items for Taco Express
INSERT INTO menu_items (restaurant_id, name, description, price, category, inventory_count) VALUES
(104, 'Beef Taco', 'Seasoned beef with toppings', 3.99, 'Taco', 100),
(104, 'Chicken Taco', 'Grilled chicken with toppings', 3.99, 'Taco', 100),
(104, 'Fish Taco', 'Battered fish with cabbage slaw', 4.99, 'Taco', 60),
(104, 'Veggie Taco', 'Black beans and grilled vegetables', 3.49, 'Taco', 80),
(104, 'Burrito', 'Large flour tortilla with choice of filling', 9.99, 'Main', 70),
(104, 'Nachos', 'Tortilla chips with cheese and toppings', 8.99, 'Appetizer', 90),
(104, 'Guacamole', 'Fresh avocado dip with chips', 7.99, 'Appetizer', 50);

-- Sample menu items for Mediterranean Delights
INSERT INTO menu_items (restaurant_id, name, description, price, category, inventory_count) VALUES
(105, 'Chicken Shawarma', 'Marinated chicken with tahini sauce', 12.99, 'Main', 60),
(105, 'Falafel Wrap', 'Crispy falafel with vegetables', 10.99, 'Main', 70),
(105, 'Hummus Plate', 'Creamy hummus with pita bread', 8.99, 'Appetizer', 80),
(105, 'Greek Salad', 'Fresh vegetables with feta cheese', 9.99, 'Salad', 60),
(105, 'Baklava', 'Sweet pastry with honey and nuts', 5.99, 'Dessert', 40),
(105, 'Tzatziki', 'Yogurt and cucumber dip', 4.99, 'Appetizer', 90),
(105, 'Pita Bread', 'Warm pita bread (6 pieces)', 3.99, 'Side', 100);

-- Sample drivers
INSERT INTO drivers (id, name, phone, vehicle_type, status) VALUES
(201, 'John Driver', '555-2001', 'Car', 'available'),
(202, 'Sarah Wheeler', '555-2002', 'Motorcycle', 'available'),
(203, 'Mike Delivery', '555-2003', 'Bicycle', 'available'),
(204, 'Anna Speed', '555-2004', 'Car', 'available');

-- Sample beverages (common items for all restaurants)
INSERT INTO menu_items (restaurant_id, name, description, price, category, inventory_count) VALUES
(101, 'Coke', 'Coca-Cola', 2.99, 'Beverage', 100),
(101, 'Diet Coke', 'Diet Coca-Cola', 2.99, 'Beverage', 100),
(101, 'Sprite', 'Lemon-lime soda', 2.99, 'Beverage', 100),
(102, 'Coke', 'Coca-Cola', 2.99, 'Beverage', 100),
(102, 'Diet Coke', 'Diet Coca-Cola', 2.99, 'Beverage', 100),
(102, 'Water', 'Bottled water', 1.99, 'Beverage', 200),
(103, 'Juice', 'Orange juice', 3.99, 'Beverage', 80),
(103, 'Iced Tea', 'Freshly brewed iced tea', 2.99, 'Beverage', 90),
(104, 'Coke', 'Coca-Cola', 2.99, 'Beverage', 100),
(104, 'Sprite', 'Lemon-lime soda', 2.99, 'Beverage', 100),
(105, 'Water', 'Bottled water', 1.99, 'Beverage', 200),
(105, 'Juice', 'Fresh orange juice', 3.99, 'Beverage', 80);