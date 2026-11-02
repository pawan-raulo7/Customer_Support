from utils.db import fetch_one
from utils.json_utils import make_json_safe

_MOCK_USERS = {
    "U001": {"user_id": "U001", "loyalty_level": "gold", "rating": 4.9, "total_orders": 15, "refund_requests": 0},
    "U002": {"user_id": "U002", "loyalty_level": "silver", "rating": 3.8, "total_orders": 4, "refund_requests": 1},
    "U003": {"user_id": "U003", "loyalty_level": "bronze", "rating": 1.9, "total_orders": 1, "refund_requests": 4},
}

def get_user_by_id(user_id: str) -> dict | None:
    """
    Fetch user profile from MySQL database, with graceful fallback to mock data.
    """
    if not user_id:
        return None

    sql = """
    SELECT 
        user_id, 
        loyalty_level, 
        rating, 
        total_orders, 
        refund_requests 
    FROM users 
    WHERE user_id = %s
    """
    
    row = fetch_one(sql, (user_id,))
    if row:
        safe_data = make_json_safe(row)
        if isinstance(safe_data, dict):
            return safe_data

    # Fallback to mock catalog for development and testing
    user_key = user_id.upper()
    if user_key in _MOCK_USERS:
        return _MOCK_USERS[user_key]

    # Dynamic fallback for any other user ID
    return {
        "user_id": user_id,
        "loyalty_level": "silver",
        "rating": 4.0,
        "total_orders": 3,
        "refund_requests": 0
    }
