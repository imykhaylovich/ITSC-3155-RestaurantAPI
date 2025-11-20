-- ==========================================
-- 1. POPULATE INDEPENDENT TABLES
-- ==========================================

-- CUSTOMERS
INSERT INTO customers (name, phone, address, email) VALUES
('Alice Johnson', '555-0101', '123 Maple St, Springfield', 'alice.j@example.com'),
('Bob Smith', '555-0102', '456 Oak Ave, Metropolis', 'bob.smith@testmail.com'),
('Charlie Brown', '555-0103', '789 Pine Ln, Gotham', 'charlie.b@comic.net'),
('Diana Prince', '555-0104', '321 Elm St, Star City', 'diana.p@amazomail.com'),
('Evan Wright', '555-0105', '654 Cedar Dr, Central City', 'evan.w@speed.org'),
('Fiona Green', '555-0106', '987 Birch Rd, Coast City', 'fiona.g@greenlight.com'),
('George Hill', '555-0107', '159 Spruce Blvd, Bludhaven', 'george.h@night.net'),
('Hannah White', '555-0108', '753 Willow Way, Keystone', 'hannah.w@ice.com');

-- PROMOTIONS
INSERT INTO promotions (promotion_code, expiration_date, discount_type, discount_value) VALUES
('SUMMER2024', '2024-08-31 23:59:59', 'percent', 15.00),
('WELCOME10', '2025-12-31 23:59:59', 'percent', 10.00),
('FREESHIP', '2024-12-31 23:59:59', 'fixed', 5.00),
('LUNCHSPECIAL', '2025-01-01 12:00:00', 'fixed', 3.00),
('BOGO50', '2024-11-30 23:59:59', 'percent', 50.00),
('FAMILYFEAST', '2025-06-15 23:59:59', 'fixed', 10.00),
('EARLYBIRD', '2024-10-31 10:00:00', 'percent', 20.00),
('WINTERSALE', '2025-02-28 23:59:59', 'percent', 25.00);

-- RESOURCES (Ingredients/Inventory)
INSERT INTO resources (name, default_unit, stock_quantity) VALUES
('Flour', 'kg', 100.00),
('Tomatoes', 'kg', 50.00),
('Mozzarella Cheese', 'kg', 40.00),
('Pepperoni', 'kg', 20.00),
('Chicken Breast', 'kg', 30.00),
('Lettuce', 'head', 60.00),
('Beef Patty', 'count', 200.00),
('Burger Bun', 'pack', 150.00);

-- MENU
INSERT INTO menu (name, price, calories, category) VALUES
('Margherita Pizza', 12.99, '800 kcal', 'Pizza'),
('Pepperoni Pizza', 14.99, '950 kcal', 'Pizza'),
('Caesar Salad', 9.99, '450 kcal', 'Salad'),
('Grilled Chicken Sandwich', 11.50, '600 kcal', 'Sandwich'),
('Cheeseburger', 10.99, '750 kcal', 'Burger'),
('Veggie Wrap', 8.99, '400 kcal', 'Wrap'),
('Spaghetti Bolognese', 13.50, '850 kcal', 'Pasta'),
('Chocolate Lava Cake', 6.99, '500 kcal', 'Dessert');

-- ==========================================
-- 2. POPULATE DEPENDENT TABLES (Level 1)
-- ==========================================

-- RECIPE (Links Menu to Resources)
-- Assuming IDs 1-8 for Menu and 1-8 for Resources based on insertion order above
INSERT INTO recipe (menu_id, resource_id, amount, unit) VALUES
(1, 1, 0.20, 'kg'), -- Margherita uses Flour
(1, 2, 0.15, 'kg'), -- Margherita uses Tomatoes
(1, 3, 0.10, 'kg'), -- Margherita uses Mozzarella
(2, 4, 0.10, 'kg'), -- Pepperoni Pizza uses Pepperoni
(3, 6, 1.00, 'head'),-- Caesar Salad uses Lettuce
(4, 5, 0.25, 'kg'), -- Chicken Sandwich uses Chicken
(5, 7, 1.00, 'count'),-- Cheeseburger uses Beef Patty
(5, 8, 1.00, 'count');-- Cheeseburger uses Bun

-- ORDERS
-- Linking to Customers (IDs 1-8) and Promotions
INSERT INTO orders (customer_id, promotion_code, tracking_number, status, subtotal, tax, total_price, order_type) VALUES
(1, 'WELCOME10', 'TRK1001', 'Completed', 25.98, 2.08, 28.06, 'delivery'),
(2, NULL, 'TRK1002', 'In Progress', 14.99, 1.20, 16.19, 'takeout'),
(3, 'SUMMER2024', 'TRK1003', 'Completed', 45.50, 3.64, 49.14, 'delivery'),
(4, NULL, 'TRK1004', 'Cancelled', 9.99, 0.80, 10.79, 'takeout'),
(5, 'LUNCHSPECIAL', 'TRK1005', 'Completed', 10.99, 0.88, 11.87, 'dine-in'),
(6, 'FREESHIP', 'TRK1006', 'Completed', 30.00, 2.40, 32.40, 'delivery'),
(7, NULL, 'TRK1007', 'Pending', 13.50, 1.08, 14.58, 'delivery'),
(8, 'BOGO50', 'TRK1008', 'Completed', 50.00, 4.00, 54.00, 'dine-in');

-- ==========================================
-- 3. POPULATE DEEPLY DEPENDENT TABLES (Level 2)
-- ==========================================

-- ORDER_DETAILS
-- Linking Orders (1-8) to Menu Items (1-8)
INSERT INTO order_details (order_id, menu_item_id, quantity, unit_price, line_total) VALUES
(1, 1, 2, 12.99, 25.98),  -- Order 1 bought 2 Margheritas
(2, 2, 1, 14.99, 14.99),  -- Order 2 bought 1 Pepperoni
(3, 5, 2, 10.99, 21.98),  -- Order 3 bought 2 Cheeseburgers
(4, 3, 1, 9.99, 9.99),    -- Order 4 bought 1 Salad
(5, 4, 1, 11.50, 11.50),  -- Order 5 bought 1 Sandwich
(6, 7, 2, 13.50, 27.00),  -- Order 6 bought 2 Pasta
(7, 8, 1, 6.99, 6.99),    -- Order 7 bought 1 Cake
(8, 6, 3, 8.99, 26.97);   -- Order 8 bought 3 Wraps

-- PAYMENTS
-- One payment per order (1-8)
INSERT INTO payments (order_id, card_last4, transaction_status, amount) VALUES
(1, '1234', 'Success', 28.06),
(2, '5678', 'Success', 16.19),
(3, '9012', 'Success', 49.14),
(4, '3456', 'Voided', 10.79),
(5, '7890', 'Success', 11.87),
(6, '1122', 'Success', 32.40),
(7, '3344', 'Pending', 14.58),
(8, '5566', 'Success', 54.00);

-- REVIEWS
-- Customers (1-8) reviewing Menu Items (1-8)
-- Note: Unique constraint on (customer_id, menu_id)
INSERT INTO reviews (customer_id, menu_id, rating, text) VALUES
(1, 1, 5.0, 'Best Margherita in town!'),
(2, 2, 4.5, 'Pepperoni was crispy, loved it.'),
(3, 5, 3.0, 'Burger was okay, but a bit dry.'),
(4, 3, 5.0, 'Fresh and crisp salad.'),
(5, 4, 4.0, 'Good sandwich, but fries were cold.'),
(6, 7, 4.8, 'Authentic bolognese taste.'),
(7, 8, 5.0, 'The lava cake is to die for!'),
(8, 6, 2.0, 'Wrap fell apart immediately.');