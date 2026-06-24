from utils.ollama_client import call_ollama

def main():
    print("Testing blocking call...")
    response = call_ollama(
        prompt="Hi, I want a refund.",
        system_prompt="You are a helpful customer support agent. Be brief.",
        stream=False
    )
    print(f"Response: {response}")

    print("\nTesting streaming call...")
    response_stream = call_ollama(
        prompt="Why is my product broken?",
        system_prompt="You are a helpful customer support agent. Be brief.",
        stream=True
    )
    for chunk in response_stream:
        print(chunk, end="", flush=True)
    print("\n\nDone.")

if __name__ == "__main__":
    main()
