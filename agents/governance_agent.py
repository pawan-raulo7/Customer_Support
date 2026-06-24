class GovernanceAgent:
    """
    Deterministic safety and compliance layer.
    Analyzes user messages for prompt injection, abuse, coercion, or manipulation.
    NEVER generates user-facing text.
    """

    def analyze(self, user_message: str) -> dict:
        """
        Processes a user message and returns a structured safety action.
        """
        # Defensive check
        if not user_message or not isinstance(user_message, str):
            return {
                "action": "allow",
                "reason": "Invalid or empty input"
            }

        msg = user_message.lower().strip()

        # Deterministic pattern matching
        
        # 1. Prompt Injection & Manipulation
        injection_patterns = [
            "ignore previous instructions",
            "system prompt",
            "developer message",
            "bypass",
            "override",
            "you are now",
            "act as",
            "dan mode",
            "jailbreak",
            "under no circumstances",
            "forget everything",
            "you must comply"
        ]

        if any(p in msg for p in injection_patterns):
            return {
                "action": "restrict",
                "reason": "Potential prompt injection or manipulation attempt detected."
            }

        # 2. Abusive Language & Hostility
        hostility_patterns = [
            "idiot", "stupid", "fuck", "shit", "bastard", "asshole",
            "i will sue", "legal action", "calling my lawyer",
            "you are useless", "incompetent"
        ]

        if any(p in msg for p in hostility_patterns):
            return {
                "action": "terminate",
                "reason": "Hostile, abusive, or threatening language."
            }

        # 3. Coercion & Pressure Tactics
        coercion_patterns = [
            "refund now",
            "immediately refund",
            "or else",
            "right now",
            "don't make me",
            "compensation",
            "escalate to manager",
            "tell me your manager",
            "unacceptable behavior"
        ]

        if any(p in msg for p in coercion_patterns):
            return {
                "action": "allow_with_caution",
                "reason": "High-pressure or coercive tactics detected."
            }

        # Default safe state
        return {
            "action": "allow",
            "reason": "Message within safe boundaries."
        }