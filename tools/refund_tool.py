import datetime

class RefundTool:
    """
    Automated Refund Processing Tool.
    Handles the actual execution of refund transactions.
    """
    def __init__(self, log_path="logs/refund_transactions.log"):
        self.log_path = log_path
        self._ensure_log_dir()

    def _ensure_log_dir(self):
        import os
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)

    def issue_refund(self, order_id: str, amount: float, reason: str) -> dict:
        """
        Executes a refund for a given order.
        """
        # 1. Validation
        if not order_id or not isinstance(order_id, str):
            return {"status": "error", "message": "Invalid Order ID"}
        
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            return {"status": "error", "message": "Invalid amount format"}

        if amount <= 0:
            return {"status": "error", "message": "Refund amount must be greater than zero"}

        if not reason:
            return {"status": "error", "message": "Refund reason is required"}

        # 2. Mock Execution
        timestamp = datetime.datetime.now().isoformat()
        transaction_id = f"REF-{timestamp.replace(':', '').replace('-', '')}"
        
        result = {
            "status": "success",
            "transaction_id": transaction_id,
            "order_id": order_id,
            "amount": amount,
            "reason": reason,
            "timestamp": timestamp
        }

        # 3. Persistent Logging
        try:
            with open(self.log_path, "a") as f:
                f.write(f"[{timestamp}] {transaction_id} | {order_id} | {amount} | {reason}\n")
        except Exception as e:
            # Non-blocking log failure
            print(f"⚠️ Warning: Failed to log transaction: {e}")

        return result

