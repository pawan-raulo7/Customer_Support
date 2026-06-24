from config import OLLAMA_URL, OLLAMA_MODEL as MODEL
import requests
import time
import json


def call_ollama(prompt, system_prompt=None, retries=2, backoff=1.0, stream=False):
    """
    Call local Ollama instance with retries and exponential backoff.
    Supports both blocking and streaming modes.
    """
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": stream,
    }

    last_exc = None
    for attempt in range(retries + 1):
        try:
            if stream:
                return _stream_request(payload)
            
            resp = requests.post(OLLAMA_URL, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "").strip()
        except Exception as e:
            last_exc = e
            if attempt < retries:
                time.sleep(backoff * (attempt + 1))

    # If all retries fail, return a professional error message
    return (
        "I'm sorry, I'm experiencing some technical difficulties connecting to my brain. "
        "Please try again in a moment."
    )

def _stream_request(payload):
    """
    Helper to handle streaming response from Ollama.
    """
    try:
        print(f"DEBUG: calling _stream_request with {len(payload.get('messages', []))} messages")
        with requests.post(OLLAMA_URL, json=payload, timeout=10, stream=True) as resp:
            print(f"DEBUG: Ollama stream status: {resp.status_code}")
            resp.raise_for_status()
            for line in resp.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    try:
                        chunk = json.loads(decoded_line)
                        text = chunk.get("message", {}).get("content", "")
                        if text:
                            yield text
                        if chunk.get("done"):
                            break
                    except json.JSONDecodeError:
                        print(f"DEBUG: Failed to decode JSON line: {decoded_line}")
                        continue
    except Exception as e:
        error_msg = f"\n[Ollama Stream Error] {e}. URL: {OLLAMA_URL}\n"
        print(f"DEBUG: {error_msg}")
        yield error_msg


