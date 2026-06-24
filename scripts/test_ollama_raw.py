import requests
import json

def test_ollama_raw():
    url = "http://127.0.0.1:11434/api/generate"
    payload = {
        "model": "mistral",
        "prompt": "Say hello",
        "stream": False
    }
    
    print(f"Calling Ollama (Sync) at {url}...")
    try:
        resp = requests.post(url, json=payload, timeout=10)
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_ollama_raw_stream():
    url = "http://127.0.0.1:11434/api/generate"
    payload = {
        "model": "mistral",
        "prompt": "Say hello",
        "stream": True
    }
    
    print(f"\nCalling Ollama (Stream) at {url}...")
    try:
        resp = requests.post(url, json=payload, timeout=10, stream=True)
        print(f"Status: {resp.status_code}")
        for line in resp.iter_lines():
            if line:
                chunk = json.loads(line.decode('utf-8'))
                print(f"[{chunk.get('response', '')}]", end="", flush=True)
                if chunk.get("done"):
                    break
        print("\nStream finished.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_ollama_raw()
    test_ollama_raw_stream()
