from utils.langgraph_setup import create_support_graph
from utils.product_repo import get_product_by_id
from utils.user_repo import get_user_by_id
import uuid

print("🔥 main.py loaded with LangGraph orchestration")


def main():
    print("✅ main() started")

    # -----------------------------
    # 🔐 PRE-CHAT INITIALIZATION
    # -----------------------------
    chat_id = str(uuid.uuid4())
    print(f"\n🆔 Chat ID: {chat_id}")

    # -----------------------------
    # 👤 USER IDENTIFICATION
    # -----------------------------
    user_id = input("\nEnter User ID: ").strip()

    user_profile = get_user_by_id(user_id)
    if not user_profile:
        print(f"\n❌ User '{user_id}' not found. Cannot start chat.")
        return

    # -----------------------------
    # 📦 PRODUCT IDENTIFICATION
    # -----------------------------
    product_id = input("Enter Product ID: ").strip().upper()

    product_data = get_product_by_id(product_id)
    if not product_data:
        print(f"\n❌ Product '{product_id}' not found. Cannot start chat.")
        return

    # -----------------------------
    # 📄 ORDER CONTEXT (BASIC)
    # -----------------------------
    order_data = {
        "order_id": f"ORD-{uuid.uuid4().hex[:8]}",
        "status": "delivered",
        "product_id": product_id,
        "user_id": user_id
    }

    # -----------------------------
    # 🕸️ LANGGRAPH INITIALIZATION
    # -----------------------------
    print("🕸️ Compiling support graph...")
    graph = create_support_graph()

    print("\n💬 Chat started. Type 'exit' to end.")

    # -----------------------------
    # 💬 CHAT LOOP
    # -----------------------------
    while True:
        user_message = input("\nUser: ").strip()

        if user_message.lower() in ["exit", "quit"]:
            print("👋 Chat ended")
            break

        print("Thinking...", end="\r")

        # 🚀 Invoke the Graph
        initial_state = {
            "chat_id": chat_id,
            "user_message": user_message,
            "user_profile": user_profile,
            "order_data": order_data,
            "product_data": product_data,
            "governance_result": None,
            "technical_result": None,
            "approval_result": None,
            "agent_reply": None,
            "stream_output": True  # Enable streaming for the support agent
        }

        # Run the graph
        final_state = graph.invoke(initial_state)

        # Handle Agent Reply
        reply = final_state.get("agent_reply")
        
        # If the reply was generated via streaming, it was already printed by the agent.
        # We only need to print here if it's a fallback or governance termination
        # which are returned directly without streaming.
        if not initial_state.get("stream_output", False):
            print(" " * 12, end="\r")  # Clear "Thinking..."
            print("Agent: ", end="", flush=True)
            msg = reply or "I'm sorry, I'm having trouble processing that."
            print(msg)
        elif reply and initial_state.get("stream_output", False) and final_state.get("governance_result", {}).get("action") in ["terminate", "restrict"]:
            # Governance terminations don't use the streaming agent, so we must print them here
            print(" " * 12, end="\r")  # Clear "Thinking..."
            print("Agent: ", end="", flush=True)
            print(reply)


if __name__ == "__main__":
    print("🚀 calling main()")
    main()
