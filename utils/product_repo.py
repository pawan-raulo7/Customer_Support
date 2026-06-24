from utils.db import fetch_one
from utils.json_utils import make_json_safe

def get_product_by_id(product_id: str) -> dict | None:
    """
    Fetch product data from MySQL database.
    """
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
    return make_json_safe(row) if row else None
