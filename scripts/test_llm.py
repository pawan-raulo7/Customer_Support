import sys
import os
import argparse

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.llm_factory import get_llm_response
from config import LLM_BACKEND, GEMINI_API_KEY, OLLAMA_URL

def test_backend(backend_name, stream=False):
    print(f"\n--- Testing Backend: {backend_name} (Stream={stream}) ---")
    
    # Temporarily override LLM_BACKEND in config module if needed, 
    # but better to just test what's currently configured or pass it through.
    # For simplicity, we just use the current configuration.
    
    prompt = "Hello, this is a test message. Please respond with 'Test successful'."
    system_prompt = "You are a test assistant."
    
    try:
        response = get_llm_response(prompt, system_prompt=system_prompt, stream=stream)
        
        if stream:
            print("Response: ", end="", flush=True)
            full_text = ""
            for chunk in response:
                print(chunk, end="", flush=True)
                full_text += chunk
            print("\n")
            if "Test successful" in full_text:
                print("✅ Test PASSED")
            else:
                print("⚠️ Test RECEIVED RESPONSE but content was not as expected.")
        else:
            print(f"Response: {response}")
            if "Test successful" in response:
                print("✅ Test PASSED")
            elif "technical difficulties" in response or "WinError" in response or "Connection" in response:
                print("❌ Test FAILED: Connection error or technical difficulty.")
            else:
                print("⚠️ Test RECEIVED RESPONSE but content was not as expected.")
                
    except Exception as e:
        print(f"❌ Test CRASHED: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test LLM connectivity.")
    parser.add_argument("--stream", action="store_true", help="Enable streaming mode")
    args = parser.parse_args()

    print(f"Current Configured Backend: {LLM_BACKEND}")
    if LLM_BACKEND == "ollama":
        print(f"Ollama URL: {OLLAMA_URL}")
    elif LLM_BACKEND == "gemini":
        print(f"Gemini API Key: {'Present' if GEMINI_API_KEY else 'MISSING'}")

    test_backend(LLM_BACKEND, stream=args.stream)
