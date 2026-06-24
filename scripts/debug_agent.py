from agents.customer_agent import CustomerSupportAgent
import json

def test_agent_sync():
    print("-" * 20)
    print("Testing Agent (Sync)...")
    agent = CustomerSupportAgent()
    reply = agent.respond(
        chat_id="test_chat_sync",
        user_message="Hello",
        user_profile={"name": "Test User"},
        order_data={},
        product_data={},
        governance_result={"action": "allow"},
        stream=False
    )
    print(f"Type of reply: {type(reply)}")
    print(f"Sync Reply Output: |{reply}|")

def test_agent_stream():
    print("-" * 20)
    print("Testing Agent (Stream)...")
    agent = CustomerSupportAgent()
    reply = agent.respond(
        chat_id="test_chat_stream",
        user_message="Hello",
        user_profile={"name": "Test User"},
        order_data={},
        product_data={},
        governance_result={"action": "allow"},
        stream=True
    )
    
    print(f"Type of reply: {type(reply)}")
    print("Stream Reply Output: ", end="", flush=True)
    if hasattr(reply, "__iter__") and not isinstance(reply, str):
        count = 0
        for chunk in reply:
            print(f"[{chunk}]", end="", flush=True)
            count += 1
        print(f"\nTotal chunks: {count}")
    else:
        print(f"(Not an iterator) |{reply}|")

if __name__ == "__main__":
    try:
        test_agent_sync()
        test_agent_stream()
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    try:
        test_agent_sync()
        test_agent_stream()
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
