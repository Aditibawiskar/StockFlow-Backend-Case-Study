/* PART 2: DATABASE SCHEMA DESIGN
Assumptions:
1. Multi-tenancy: Added `company_id` to Products/Warehouses to segregate B2B clients.
2. Tracking History: Added `inventory_logs` to track changes (audit trail).
3. Bundles: Implemented a self-referencing Many-to-Many relationship table.
*/

-- 1. Companies (Tenants)
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Warehouses (Belong to a Company)
CREATE TABLE warehouses (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id),
    name VARCHAR(255) NOT NULL,
    location TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Suppliers (Global or Company specific - assuming Company specific here)
CREATE TABLE suppliers (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id),
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255),
    lead_time_days INT DEFAULT 7
);

-- 4. Products (The core entity)
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id),
    sku VARCHAR(50) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    low_stock_threshold INT DEFAULT 10, -- Needed for Part 3 API
    last_sold_at TIMESTAMP, -- Needed to track "recent sales activity"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, sku) -- SKUs must be unique within a company
);

-- 5. Product Suppliers (Many-to-Many: One product can have multiple suppliers)
CREATE TABLE product_suppliers (
    product_id INT REFERENCES products(id),
    supplier_id INT REFERENCES suppliers(id),
    cost_price DECIMAL(10, 2),
    PRIMARY KEY (product_id, supplier_id)
);

-- 6. Inventory (Tracks stock per warehouse)
CREATE TABLE inventory (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id),
    warehouse_id INT REFERENCES warehouses(id),
    quantity INT NOT NULL DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(product_id, warehouse_id) -- Prevent duplicate rows for same product in same warehouse
);

-- 7. Bundles (Handling "Products containing other products")
CREATE TABLE product_bundles (
    parent_product_id INT REFERENCES products(id),
    child_product_id INT REFERENCES products(id),
    quantity_required INT NOT NULL,
    PRIMARY KEY (parent_product_id, child_product_id)
);

-- 8. Inventory Logs (Audit Trail for "Track when inventory levels change")
CREATE TABLE inventory_logs (
    id SERIAL PRIMARY KEY,
    inventory_id INT REFERENCES inventory(id),
    change_amount INT NOT NULL, -- Can be positive (restock) or negative (sale)
    reason VARCHAR(50), -- e.g., 'SALE', 'RESTOCK', 'DAMAGE'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

/* GAPS IDENTIFIED (Questions for Product Team):
1. Currency: Do we need to support multiple currencies for international warehouses?
2. Unit of Measure: Do we need to track items in kgs/liters or just units?
3. User Access: Do we need a `users` table to track WHO made the inventory change?
*/