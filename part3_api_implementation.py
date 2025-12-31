from flask import Flask, jsonify, request
from datetime import datetime, timedelta

# Mocking database models for the purpose of the case study structure
# In a real app, these would be SQLAlchemy models
app = Flask(__name__)

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def get_low_stock_alerts(company_id):
    """
    Returns low-stock alerts for a specific company.
    
    Business Rules Implemented:
    1. Filter by Company ID (Multi-tenancy).
    2. Check Quantity < Threshold.
    3. Filter for "Recent Sales Activity" (Assumed last 30 days).
    4. Calculate "Days Until Stockout" based on simple velocity assumption.
    """
    
    # 1. Define "Recent Activity" window (e.g., last 30 days)
    recent_activity_limit = datetime.now() - timedelta(days=30)
    
    results = []
    
    try:
        # Pseudo-code for Database Query logic:
        # SELECT * FROM products p
        # JOIN inventory i ON p.id = i.product_id
        # JOIN warehouses w ON i.warehouse_id = w.id
        # LEFT JOIN product_suppliers ps ON p.id = ps.product_id
        # WHERE p.company_id = {company_id}
        # AND i.quantity < p.low_stock_threshold
        # AND p.last_sold_at > {recent_activity_limit}
        
        # Mock Data representing the DB query result for demonstration
        mock_db_rows = [
            {
                "product": {"id": 123, "name": "Widget A", "sku": "WID-001", "threshold": 20, "last_sold_at": datetime.now()},
                "warehouse": {"id": 456, "name": "Main Warehouse"},
                "inventory": {"current": 5},
                "supplier": {"id": 789, "name": "Supplier Corp", "email": "orders@supplier.com"}
            }
        ]
        
        for row in mock_db_rows:
            # Business Logic: Days until stockout
            # Assumption: We sell avg 0.5 units per day. 
            # In production, this would be calculated from order history table.
            daily_sales_velocity = 0.5 
            days_until_stockout = int(row['inventory']['current'] / daily_sales_velocity) if daily_sales_velocity > 0 else 999

            alert = {
                "product_id": row['product']['id'],
                "product_name": row['product']['name'],
                "sku": row['product']['sku'],
                "warehouse_id": row['warehouse']['id'],
                "warehouse_name": row['warehouse']['name'],
                "current_stock": row['inventory']['current'],
                "threshold": row['product']['threshold'],
                "days_until_stockout": days_until_stockout,
                "supplier": {
                    "id": row['supplier']['id'],
                    "name": row['supplier']['name'],
                    "contact_email": row['supplier']['email']
                }
            }
            results.append(alert)
            
        return jsonify({
            "alerts": results,
            "total_alerts": len(results)
        }), 200

    except Exception as e:
        return jsonify({"error": "Failed to fetch alerts", "details": str(e)}), 500