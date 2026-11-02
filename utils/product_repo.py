from utils.db import fetch_one
from utils.json_utils import make_json_safe

_MOCK_PRODUCTS = {
    "P101": {
        "product_id": "P101",
        "product_name": "Pro Wireless Noise-Canceling Headphones",
        "product_type": "Electronics",
        "price": 199.99,
        "warranty_days": 365,
        "is_refundable": 1,
        "high_value": 0
    },
    "P102": {
        "product_id": "P102",
        "product_name": "4K Ultra Gaming Monitor 27-inch",
        "product_type": "Electronics",
        "price": 499.99,
        "warranty_days": 365,
        "is_refundable": 1,
        "high_value": 0
    },
    "P103": {
        "product_id": "P103",
        "product_name": "Enterprise Productivity Suite License",
        "product_type": "Software",
        "price": 89.99,
        "warranty_days": 30,
        "is_refundable": 0,
        "high_value": 0
    },
    "P104": {
        "product_id": "P104",
        "product_name": "Enterprise AI Workstation PC",
        "product_type": "Hardware",
        "price": 5500.00,
        "warranty_days": 730,
        "is_refundable": 1,
        "high_value": 1
    }
}

def get_product_by_id(product_id: str) -> dict | None:
    """
    Fetch product data from MySQL database, with graceful fallback to mock catalog.
    """
    if not product_id:
        return None

    sql = """
    SELECT 
        product_id, 
        product_name, 
        product_type, 
        price, 
        warranty_days, 
        is_refundable, 
        high_value
    FROM products 
    WHERE product_id = %s
    """
    
    row = fetch_one(sql, (product_id,))
    if row:
        safe_data = make_json_safe(row)
        if isinstance(safe_data, dict):
            return safe_data

    # Fallback to mock catalog for development and testing
    prod_key = product_id.upper()
    if prod_key in _MOCK_PRODUCTS:
        return _MOCK_PRODUCTS[prod_key]

    # Dynamic fallback for any other product ID
    return {
        "product_id": product_id,
        "product_name": f"Product {product_id}",
        "product_type": "Electronics",
        "price": 150.00,
        "warranty_days": 180,
        "is_refundable": 1,
        "high_value": 0
    }
