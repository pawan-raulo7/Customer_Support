class TechnicalValidationAgent:
    """
    Objective issue validator.
    Matches user reports against known defect patterns.
    Does NOT assume intent (handled by Governance/Approval agents).
    """

    def validate(self, user_message: str, product_data: dict) -> dict:
        """
        Validates the technical plausibility of a reported issue.
        """
        # 1. Input Robustness
        if not user_message or not isinstance(user_message, str):
            return {
                "is_valid": False,
                "reason": "Missing or invalid user message for validation."
            }

        product_data = product_data or {}
        if not product_data:
            return {
                "is_valid": False,
                "reason": "Product context missing; cannot validate issue."
            }

        msg = user_message.lower().strip()

        # 2. Defect Pattern Matching (High Certainty)
        defect_patterns = [
            "not working", "broken", "damaged", "defective", "faulty",
            "won't turn on", "malfunctioning", "cracked", "stopped working",
            "dead pixels", "noisy", "overheating", "glitch", "failure"
        ]

        if any(p in msg for p in defect_patterns):
            return {
                "is_valid": True,
                "reason": "Reported symptoms match known product defect patterns."
            }

        # 3. Contextual Keyword Check (Low Certainty)
        # We look for generic 'issue' but filter out non-technical contexts
        if "issue" in msg or "problem" in msg:
            non_tech_contexts = [
                "refund issue", "delivery issue", "billing issue", 
                "payment issue", "shipping problem", "order problem"
            ]
            if any(x in msg for x in non_tech_contexts):
                return {
                    "is_valid": False,
                    "reason": "Generic keyword detected but context is non-technical (logistics/billing)."
                }
            
            tech_specifics = [
                "technical issue", "hardware issue", "software issue", 
                "performance issue", "quality problem", "structural issue"
            ]
            if any(x in msg for x in tech_specifics):
                return {
                    "is_valid": True,
                    "reason": "Technical nature of the issue explicitly stated."
                }

        # Default: No clear technical defect found
        return {
            "is_valid": False,
            "reason": "No verifiable technical defect patterns detected in message."
        }
