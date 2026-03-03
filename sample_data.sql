-- Sample data for Grocery Store API

-- Insert categories
INSERT INTO categories (name, description, parent_id) VALUES
('Produce', 'Fresh fruits and vegetables', NULL),
('Dairy & Eggs', 'Milk, cheese, yogurt, and eggs', NULL),
('Meat & Seafood', 'Fresh and frozen meats and seafood', NULL),
('Bakery', 'Fresh bread, pastries, and baked goods', NULL),
('Pantry', 'Canned goods, pasta, rice, and dry goods', NULL),
('Frozen Foods', 'Frozen meals, vegetables, and desserts', NULL),
('Beverages', 'Drinks and beverages', NULL),
('Snacks', 'Chips, crackers, and snack foods', NULL),
('Health & Beauty', 'Personal care and health products', NULL),
('Household', 'Cleaning supplies and household items', NULL);

-- Insert subcategories
INSERT INTO categories (name, description, parent_id) VALUES
('Fresh Fruits', 'Seasonal and tropical fruits', 1),
('Fresh Vegetables', 'Vegetables and salad greens', 1),
('Organic Produce', 'Certified organic fruits and vegetables', 1),
('Milk & Cream', 'Dairy milk and cream products', 2),
('Cheese', 'Various types of cheese', 2),
('Yogurt', 'Yogurt and probiotic drinks', 2),
('Beef', 'Fresh and ground beef', 3),
('Chicken', 'Whole and cut chicken', 3),
('Seafood', 'Fresh fish and shellfish', 3);

-- Insert sample products
INSERT INTO products (sku, name, description, category_id, brand, price, stock_quantity, unit, is_organic, is_gluten_free) VALUES
-- Produce
('PROD-001', 'Organic Bananas', 'Fresh organic bananas', 11, 'Local Farm', 0.59, 500, 'lb', true, true),
('PROD-002', 'Red Delicious Apples', 'Crisp and sweet red apples', 11, 'Washington Farms', 1.99, 300, 'lb', false, true),
('PROD-003', 'Organic Strawberries', 'Fresh organic strawberries', 11, 'Berry Best', 4.99, 150, 'lb', true, true),
('PROD-004', 'Roma Tomatoes', 'Fresh roma tomatoes', 12, 'Garden Fresh', 1.49, 400, 'lb', false, true),
('PROD-005', 'Baby Spinach', 'Pre-washed baby spinach', 12, 'Green Leaf', 3.99, 200, 'each', false, true),
('PROD-006', 'Organic Broccoli', 'Fresh organic broccoli crowns', 13, 'Organic Valley', 2.99, 180, 'each', true, true),

-- Dairy & Eggs
('DAIRY-001', 'Whole Milk', 'Fresh whole milk gallon', 14, 'Dairy Pure', 3.99, 250, 'gallon', false, true),
('DAIRY-002', '2% Milk', 'Reduced fat 2% milk', 14, 'Dairy Pure', 3.79, 300, 'gallon', false, true),
('DAIRY-003', 'Organic Milk', 'Organic whole milk', 14, 'Horizon Organic', 5.99, 150, 'gallon', true, true),
('DAIRY-004', 'Large Eggs', 'Grade A large eggs, dozen', 2, 'Happy Hen', 3.49, 400, 'dozen', false, true),
('DAIRY-005', 'Cheddar Cheese', 'Sharp cheddar cheese block', 15, 'Tillamook', 5.99, 200, 'lb', false, true),
('DAIRY-006', 'Greek Yogurt', 'Plain greek yogurt', 16, 'Chobani', 1.29, 350, 'each', false, true),

-- Meat & Seafood
('MEAT-001', 'Ground Beef 80/20', 'Fresh ground beef', 17, 'Premium Choice', 5.99, 180, 'lb', false, true),
('MEAT-002', 'Chicken Breast', 'Boneless skinless chicken breast', 18, 'Fresh Farms', 4.99, 220, 'lb', false, true),
('MEAT-003', 'Atlantic Salmon', 'Fresh atlantic salmon fillet', 19, 'Ocean Catch', 12.99, 80, 'lb', false, true),

-- Bakery
('BAKERY-001', 'White Bread', 'Sliced white bread', 4, 'Nature''s Own', 2.49, 300, 'each', false, false),
('BAKERY-002', 'Whole Wheat Bread', 'Sliced whole wheat bread', 4, 'Nature''s Own', 2.99, 250, 'each', false, false),
('BAKERY-003', 'Croissants', 'Butter croissants 6-pack', 4, 'Bakery Fresh', 4.99, 100, 'each', false, false),

-- Pantry
('PANTRY-001', 'Spaghetti Pasta', 'Traditional spaghetti pasta', 5, 'Barilla', 1.49, 500, 'each', false, false),
('PANTRY-002', 'White Rice', 'Long grain white rice', 5, 'Uncle Ben''s', 3.99, 300, 'each', false, true),
('PANTRY-003', 'Canned Tomatoes', 'Diced tomatoes', 5, 'Hunt''s', 1.29, 400, 'each', false, true),

-- Beverages
('BEV-001', 'Orange Juice', 'Pulp free orange juice', 7, 'Florida Natural', 4.99, 200, 'each', false, true),
('BEV-002', 'Coca-Cola', '12-pack cans', 7, 'Coca-Cola', 5.99, 350, 'each', false, true),
('BEV-003', 'Bottled Water', '24-pack bottled water', 7, 'Aquafina', 4.49, 400, 'each', false, true),

-- Snacks
('SNACK-001', 'Potato Chips', 'Classic potato chips', 8, 'Lay''s', 3.99, 300, 'each', false, false),
('SNACK-002', 'Tortilla Chips', 'Restaurant style tortilla chips', 8, 'Tostitos', 4.29, 280, 'each', false, true),
('SNACK-003', 'Granola Bars', 'Chewy granola bars variety pack', 8, 'Nature Valley', 5.99, 250, 'each', false, false);

-- Insert sample stores
INSERT INTO stores (name, street_address, city, state, zip_code, phone, latitude, longitude, is_active) VALUES
('Main Street Store', '123 Main St', 'Houston', 'TX', '77001', '713-555-0100', 29.760427, -95.369804, true),
('Westside Location', '456 West Ave', 'Austin', 'TX', '78701', '512-555-0200', 30.267153, -97.743061, true),
('North Dallas Store', '789 North Blvd', 'Dallas', 'TX', '75201', '214-555-0300', 32.776664, -96.796988, true),
('San Antonio Plaza', '321 Commerce St', 'San Antonio', 'TX', '78205', '210-555-0400', 29.424122, -98.493628, true);

-- Insert store inventory (sample)
INSERT INTO store_inventory (store_id, product_id, quantity, aisle, shelf) VALUES
-- Main Street Store inventory
(1, 1, 200, 'A1', 'Bottom'),
(1, 2, 150, 'A1', 'Middle'),
(1, 3, 80, 'A1', 'Top'),
(1, 4, 180, 'A2', 'Bottom'),
(1, 7, 100, 'B1', 'Cooler'),
(1, 8, 120, 'B1', 'Cooler'),
(1, 10, 150, 'B2', 'Cooler'),
(1, 13, 80, 'C1', 'Meat');

-- Insert sample users (passwords are hashed versions of 'password123')
INSERT INTO users (email, password_hash, first_name, last_name, phone) VALUES
('john.doe@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYNw7dHDAQa', 'John', 'Doe', '555-0101'),
('jane.smith@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYNw7dHDAQa', 'Jane', 'Smith', '555-0102'),
('bob.johnson@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYNw7dHDAQa', 'Bob', 'Johnson', '555-0103');

-- Insert sample addresses
INSERT INTO addresses (user_id, address_type, street_address, city, state, zip_code, is_default) VALUES
(1, 'shipping', '123 Oak Street', 'Houston', 'TX', '77002', true),
(1, 'billing', '123 Oak Street', 'Houston', 'TX', '77002', true),
(2, 'shipping', '456 Elm Avenue', 'Austin', 'TX', '78702', true),
(3, 'shipping', '789 Pine Road', 'Dallas', 'TX', '75202', true);

-- Insert sample coupons
INSERT INTO coupons (code, description, discount_type, discount_value, start_date, end_date, usage_limit) VALUES
('SAVE10', '10% off your order', 'percentage', 10.00, '2026-01-01', '2026-12-31', 1000),
('FREESHIP', 'Free shipping on orders over $50', 'fixed', 5.99, '2026-01-01', '2026-06-30', 500),
('SPRING25', '$25 off orders over $100', 'fixed', 25.00, '2026-03-01', '2026-05-31', 200);
