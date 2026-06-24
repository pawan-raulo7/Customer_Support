from agents.customer_agent import CustomerSupportAgent
import sys

def debug():
    print("--- START DEBUG ---")
    agent = CustomerSupportAgent()
    
    ctx = {
        "chat_id": "debug_123",
        "user_message": "Hello",
        "user_profile": {"name": "Bot"},
        "order_data": {},
        "product_data": {},
        "governance_result": {"action": "allow"}
    }
    
    print("\n[1] Testing Sync Mode...")
    res_sync = agent.respond(**ctx, stream=False)
    print(f"Type (Sync): {type(res_sync)}")
    print(f"Content (Sync): |{res_sync}|")
    
    print("\n[2] Testing Stream Mode...")
    res_stream = agent.respond(**ctx, stream=True)
    print(f"Type (Stream): {type(res_stream)}")
    
    if hasattr(res_stream, "__iter__") and not isinstance(res_stream, str):
        print("Iterating over chunks:")
        count = 0
        for chunk in res_stream:
            print(f"  Chunk {count}: |{chunk}|")
            count += 1
        print(f"Finished. Total chunks: {count}")
    else:
        print(f"Not an iterator: |{res_stream}|")
    
    print("\n--- END DEBUG ---")

if __name__ == "__main__":
    debug()
