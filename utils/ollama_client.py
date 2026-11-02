import requests
import time
import json
from typing import Generator, Optional, Union
from config import OLLAMA_URL, OLLAMA_MODEL as MODEL


def _get_chat_url() -> str:
    url = (OLLAMA_URL or "http://localhost:11434/api/chat").strip()
    if url.endswith("/api/generate"):
        return url.replace("/api/generate", "/api/chat")
    if not url.endswith("/api/chat"):
        return url.rstrip("/") + "/api/chat"
    return url


def call_ollama(
    prompt: str,
    system_prompt: Optional[str] = None,
    retries: int = 2,
    backoff: float = 1.0,
    stream: bool = False
) -> Union[str, Generator[str, None, None]]:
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

    chat_url = _get_chat_url()
    last_error: Optional[Exception] = None

    for attempt in range(retries + 1):
        try:
            if stream:
                return _stream_request(payload, chat_url=chat_url)
            
            resp = requests.post(chat_url, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            return str(data.get("message", {}).get("content", "")).strip()
        except Exception as e:
            last_error = e
            if attempt < retries:
                time.sleep(backoff * (attempt + 1))

    # If all retries fail, return a professional error message
    if last_error:
        print(f"⚠️ Ollama connection failed after {retries + 1} attempts: {last_error}")
    return (
        "I'm sorry, I'm experiencing some technical difficulties connecting to my brain. "
        "Please try again in a moment."
    )


def _stream_request(payload: dict, chat_url: Optional[str] = None) -> Generator[str, None, None]:
    """
    Helper to handle streaming response from Ollama.
    """
    url = chat_url or _get_chat_url()
    try:
        with requests.post(url, json=payload, timeout=10, stream=True) as resp:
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
                        continue
    except Exception as e:
        error_msg = f"\n[Ollama Stream Error] {e}. URL: {url}\n"
        yield error_msg
