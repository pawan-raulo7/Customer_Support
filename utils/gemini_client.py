from config import GEMINI_API_KEY
import requests
import json

def call_gemini_api(prompt, api_key=None, system_prompt=None, model_params=None):
    """
    Call Gemini API with structured prompt and system context.
    Ensures safety and provides a default response if generation fails.
    """
    if not api_key:
        api_key = GEMINI_API_KEY
    
    if not api_key:
        return "[System Error] Gemini API key missing."

    model = "gemini-2.0-flash-lite"
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{model}:generateContent"
        f"?key={api_key}"
    )

    # Construct the instruction / system prompt if provided
    contents = []
    if system_prompt:
        # In Gemini API, system instructions can be passed in a specific field,
        # but for simplicity in this implementation, we prepend it or use the 'system_instruction' field if provided by payload.
        # Here we follow the structure used in the existing code but cleaner.
        full_text_prompt = f"SYSTEM INSTRUCTIONS:\n{system_prompt}\n\nUSER INPUT:\n{prompt}"
    else:
        full_text_prompt = prompt

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": full_text_prompt}]
            }
        ],
        "generationConfig": {
            "temperature": model_params.get("temperature", 0.4) if model_params else 0.4,
            "maxOutputTokens": model_params.get("max_tokens", 512) if model_params else 512
        }
    }

    resp = None
    try:
        resp = requests.post(url, json=payload, timeout=30)
        resp.raise_for_status()
    except requests.exceptions.HTTPError as e:
        status = resp.status_code if resp is not None else "HTTP Error"
        text = resp.text if resp is not None else str(e)
        return f"[Gemini API Error] {status}: {text}"
    except Exception as e:
        return f"[Network Error] {e}"

    data = resp.json()
    
    # Parse candidates
    text = ""
    candidates = data.get("candidates", [])
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        for p in parts:
            text += p.get("text", "")

    if not text.strip():
        return (
            "I apologize, but I'm having trouble processing that right now. "
            "Could you please rephrase your request?"
        )

    return text.strip()

