# StockFlow Backend Case Study
**Submitted by:** Aditi Bawiskar  
**Role:** Backend Engineering Intern

## Overview
This repository contains the solution for the Bynry Backend Case Study. The solution includes debugging a faulty API, designing a scalable database schema for a B2B SaaS context, and implementing a complex business logic endpoint.

## Structure
* `part1_debugging.py`: Corrected Python/Flask endpoint with transaction atomicity and validation.
* `part2_schema.sql`: SQL Schema design for the multi-tenant inventory system.
* `part3_api_implementation.py`: Implementation of the Low Stock Alert API.

## Part 1: Debugging Approach
**Issues Identified:**
1.  **Atomicity Violation:** The original code used two separate `db.session.commit()` calls. If the second one failed, we would have a "Product" without "Inventory". **Fix:** Moved to a single commit.
2.  **Missing Validation:** Negative prices or quantities were allowed. **Fix:** Added input checks.
3.  **Error Handling:** No `try-except` blocks meant 500 crashes on duplicate SKUs. **Fix:** Added `IntegrityError` handling.

## Part 2: Database Design Decisions
**Key Decisions:**
* **Multi-tenancy:** All primary entities (`products`, `warehouses`) include `company_id` to strictly segregate data between B2B clients.
* **Audit Trail:** Created an `inventory_logs` table. In B2B logistics, knowing *who* changed stock and *why* (Damage vs. Sale) is critical.
* **Bundles:** Used a self-referencing many-to-many table `product_bundles` to allow products to be composed of other products.

**Gaps Identified (Questions for Product Team):**
* How do we handle currency conversion for international warehouses?
* Do we need "Batch/Lot tracking" for perishable goods?

## Part 3: API Implementation
**Assumptions:**
* `low_stock_threshold` is stored at the Product level (though it could be overridden at the Warehouse level in V2).
* "Recent Sales Activity" is defined as sales within the last 30 days.
* `days_until_stockout` is calculated based on a simple average daily sales velocity (mocked in the code).

## Running the Code
The Python files utilize `Flask` and pseudo-SQLAlchemy logic. They are designed to be reviewed for logic and structure.