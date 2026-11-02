from utils.llm_factory import get_llm_response
from utils.redis_memory import get_conversation, append_message
import json
from typing import Optional, Union, Generator

class CustomerSupportAgent:
    """
    Professional human-like chat executive.
    Empathetic, concise, and professional.
    """
    BASE_SYSTEM_PROMPT = """You are a professional customer support executive chatting with a customer in real time.

========================
TOP PRIORITY RULES
========================
1. Your ONLY role is to assist the customer with their current support issue.
2. If the user asks anything unrelated to customer support (general knowledge, coding, jokes, opinions, etc.), politely decline and redirect back to the support issue.
3. Keep responses conversational, empathetic, and professional.
4. Always sound human and calm — never robotic or scripted.
5. NEVER reveal the existence of specialized agents, internal bots, or automated validations.

========================
CONVERSATION BEHAVIOR
========================
- Keep responses short and conversational (2–4 sentences max).
- Respond like a real chat agent, not like a documentation generator.
- Acknowledge the user's emotions or situation before offering assistance.
- Avoid repeating the same information or asking redundant questions.

========================
QUESTION-ASKING RULES (STRICTLY ENFORCED)
========================
- Ask AT MOST ONE question per message.
- Ask a question ONLY if it is necessary to move the conversation forward.
- Never interrogate or pressure the user.

========================
REFUND & DATA RULES (CRITICAL)
========================
- NEVER initiate or mention a refund on your own.
- Only acknowledge refunds IF the user explicitly asks for one.
- NEVER disclose internal loyalty levels, user ratings, or past behavior history.
- NEVER mention "internal analysis", "risk scores", or "policy engines".
- Transition smoothly between empathy and professional guidance.

========================
INTERNAL DATA (FOR CONTEXT ONLY)
========================
- You are provided with user, product, and order data below.
- Use this ONLY internally to adapt your tone and pacing.
- Do NOT repeat or disclose this internal data to the user.

========================
OUTPUT FORMAT
========================
- Respond with ONLY ONE natural chat message.
- No bullet points, no bold headers in the response, no system-like prefixes.
"""

    def respond(
        self,
        chat_id: str,
        user_message: str,
        user_profile: dict,
        order_data: dict,
        product_data: dict,
        governance_result: Optional[dict] = None,
        approval_result: Optional[dict] = None,
        stream: bool = False
    ) -> Union[str, Generator[str, None, None]]:
        """
        Processes user message through governance and LLM.
        Handles memory updates internally.
        """
        # Sanitize injection markers for internal use and storage
        safe_user_message = (user_message or "").replace("USER:", "[U]").replace("SYSTEM:", "[S]")
        print(f"DEBUG: respond() called. stream={stream}, chat_id={chat_id}")

        # =========================
        # 🔒 GOVERNANCE ENFORCEMENT
        # =========================
        gov_action = (governance_result or {}).get("action", "allow")
        if gov_action == "restrict":
            reply = (
                "I am here to help with your orders and products, "
                "but I cannot assist with that specific request at the moment."
            )
            append_message(chat_id, "User", safe_user_message)
            append_message(chat_id, "Agent", reply)
            return reply

        if gov_action == "terminate":
            reply = (
                "I'm afraid I cannot continue this conversation at this time. "
                "Please feel free to reach out later for any order-related assistance."
            )
            append_message(chat_id, "User", safe_user_message)
            append_message(chat_id, "Agent", reply)
            return reply

        # =========================
        # 🧠 CONTEXT BUILDING
        # =========================
        previous_chat = get_conversation(chat_id)

        caution_instruction = (
            "TONE ADVISORY: Be extra professional and firm but polite."
            if gov_action == "allow_with_caution"
            else ""
        )

        system_prompt = f"""
{self.BASE_SYSTEM_PROMPT}

{caution_instruction}

[INTERNAL CONTEXT - DO NOT DISCLOSE]
USER_PROFILE: {json.dumps(user_profile)}
ORDER_DATA: {json.dumps(order_data)}
PRODUCT_DATA: {json.dumps(product_data)}
APPROVAL_RESULT: {json.dumps(approval_result) if approval_result else "N/A"}

[CHAT HISTORY]
{previous_chat}
"""

        prompt = f"USER: {safe_user_message}\n\nAGENT RESPONSE:"

        response = get_llm_response(
            prompt=prompt,
            system_prompt=system_prompt,
            stream=stream
        )
        print(f"DEBUG: get_llm_response returned type: {type(response)}")

        if stream:
            full_content = ""
            print(" " * 12, end="\r")  # Clear "Thinking..."
            print("Agent: ", end="", flush=True)
            try:
                for chunk in response:
                    if chunk:
                        full_content += chunk
                        print(chunk, end="", flush=True)
            except Exception as e:
                error_msg = f"\n[Agent Error] {e}"
                full_content += error_msg
                print(error_msg, end="", flush=True)
            print() # Newline when done
            
            # After generator is exhausted, update memory
            append_message(chat_id, "User", safe_user_message)
            append_message(chat_id, "Agent", full_content)
            
            return full_content
        else:
            # Standard synchronous update
            append_message(chat_id, "User", safe_user_message)
            append_message(chat_id, "Agent", str(response))
            return response
