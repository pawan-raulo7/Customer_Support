
import os

import requests
from dotenv import load_dotenv

load_dotenv()

VAPI_API_URL = "https://api.vapi.ai"


def initiate_outbound_call(
    assistant_id: str,
    phone_number_id: str,
    customer_number: str,
) -> dict:
    api_key = os.getenv("VAPI_API_KEY")

    if not api_key:
        raise RuntimeError("VAPI_API_KEY is missing from .env.")

    response = requests.post(
        f"{VAPI_API_URL}/call",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "assistantId": assistant_id,
            "phoneNumberId": phone_number_id,
            "customer": {"number": customer_number},
        },
        timeout=30,
    )

    response.raise_for_status()
    return response.json()
