from typing import Optional

class ApprovalAgent:
    """
    Policy-driven decision engine for refunds and exceptions.
    Combines technical validity, product traits, and user history.
    NEVER leaks internal notes to the user layer.
    """

    def approve_refund(
        self,
        technical_result: Optional[dict] = None,
        product_data: Optional[dict] = None,
        user_profile: Optional[dict] = None
    ) -> dict:
        """
        Computes a risk-aware refund decision.
        """
        # 0. Defensive Normalization
        technical_result = technical_result or {}
        product_data = product_data or {}
        user_profile = user_profile or {}

        decision = {
            "approved": False,
            "confidence": "low",
            "reason": "",
            "internal_notes": []
        }

        # 1. Technical Baseline (Hard Gate)
        # If the technical agent didn't validate the issue, we deny by default.
        if not technical_result.get("is_valid"):
            decision["reason"] = "Refund denied: reported issue could not be validated."
            decision["internal_notes"].append(f"Validation failure: {technical_result.get('reason', 'No reason provided')}")
            return decision

        # 2. Risk Computation
        risk_score = 0

        # Product Risk
        if not product_data.get("is_refundable", True):
            risk_score += 2
            decision["internal_notes"].append("Non-refundable product category.")

        price = product_data.get("price") or 0
        if price >= 5000:
            risk_score += 2
            decision["internal_notes"].append(f"High-value product risk (Value: {price}).")

        # User Risk (Fairness check: default to safe values if data is missing)
        rating = user_profile.get("rating", 5.0) # Assume 5.0 if missing
        if rating < 2.5:
            risk_score += 2
            decision["internal_notes"].append(f"High-risk user profile (Rating: {rating}).")

        refund_reqs = user_profile.get("refund_requests", 0)
        if refund_reqs >= 3:
            risk_score += 2
            decision["internal_notes"].append(f"Frequent refund request history ({refund_reqs}).")

        total_orders = user_profile.get("total_orders", 1)
        if total_orders <= 1:
            risk_score += 1
            decision["internal_notes"].append("Low-volume/New user profile.")

        # 3. Policy-Based Adjustments (Loyalty Rewards)
        loyalty = str(user_profile.get("loyalty_level", "bronze")).lower()
        if loyalty == "gold":
            risk_score -= 2
            decision["internal_notes"].append("Policy adjustment: Gold loyalty risk reduction applied.")
        elif loyalty == "silver":
            risk_score -= 1
            decision["internal_notes"].append("Policy adjustment: Silver loyalty risk reduction applied.")

        # 4. Final Decision Assignment
        # Logic is defensive: higher risk scores lead to denial or lower confidence.
        if risk_score <= 1:
            decision.update({
                "approved": True,
                "confidence": "high",
                "reason": "Request meets all criteria for immediate approval."
            })
        elif risk_score <= 3:
            decision.update({
                "approved": True,
                "confidence": "medium",
                "reason": "Approved as a one-time goodwill exception."
            })
        else:
            decision.update({
                "approved": False,
                "confidence": "high",
                "reason": "Request does not meet standard policy criteria for refund."
            })
            decision["internal_notes"].append(f"Final risk score assessment: {risk_score}.")

        return decision

