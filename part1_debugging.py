from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError
# Assuming db, Product, Inventory are imported from the app's models
# from models import db, Product, Inventory

app = Flask(__name__)

@app.route('/api/products', methods=['POST'])
def create_product():
    """
    Fixed implementation of the product creation endpoint.
    
    Fixes applied:
    1. Transaction Atomicity: Removed intermediate commit. Both Product and Inventory 
       are now saved in a single transaction. If inventory fails, product is rolled back.
    2. Input Validation: Added checks for missing fields and negative values.
    3. Error Handling: Added try-except blocks to catch DB errors (like duplicate SKUs).
    4. Business Logic: Validated that price and quantity cannot be negative.
    """
    data = request.json
    
    # 1. Input Validation (Missing Fields)
    required_fields = ['name', 'sku', 'price', 'warehouse_id', 'initial_quantity']
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    # 2. Business Logic Validation (Negative values)
    if data['price'] < 0 or data['initial_quantity'] < 0:
         return jsonify({"error": "Price and Quantity cannot be negative"}), 400

    try:
        # Start Transaction (Implicit in SQLAlchemy session)
        
        # Create new product
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=data['price'],
            warehouse_id=data['warehouse_id']
        )
        db.session.add(product)
        
        # Flush to generate product.id without committing the transaction yet
        db.session.flush() 
        
        # Update inventory count
        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=data['initial_quantity']
        )
        db.session.add(inventory)
        
        # 3. Single Commit for Atomicity
        db.session.commit()
        
        return jsonify({"message": "Product created", "product_id": product.id}), 201

    except IntegrityError:
        # Catch duplicate SKU errors or Foreign Key violations
        db.session.rollback()
        return jsonify({"error": "Database integrity error. Check if SKU already exists or Warehouse ID is valid."}), 409
        
    except Exception as e:
        # Catch generic errors
        db.session.rollback()
        return jsonify({"error": f"An unexpected error occurred: {str(e)}"}), 500