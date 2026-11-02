
import os
import sys
import uuid

from dotenv import load_dotenv

from utils.user_repo import get_user_by_id
from utils.vapi_client import initiate_outbound_call

if sys.platform == "win32":
    reconfig = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfig):
        reconfig(encoding="utf-8", errors="replace")

load_dotenv()

print("Vapi Outbound Customer Support")


def main():
    print("\n=== Customer Support Phone Call ===")

    chat_id = str(uuid.uuid4())
    print(f"Chat ID: {chat_id}")

    # 1. Collect customer details
    user_id = (
        input("Enter User ID (default: U001): ").strip() or "U001"
    )

    user_profile = get_user_by_id(user_id)

    if not user_profile:
        print(f"User '{user_id}' was not found.")
        return

    order_id = input("Enter Order ID: ").strip()

    if not order_id:
        print("Order ID cannot be empty.")
        return

    customer_number = input(
        "Enter your phone number with country code (e.g., +91XXXXXXXXXX): "
    ).strip()

    if not customer_number:
        print("Phone number cannot be empty.")
        return

    # 2. Read Vapi configuration
    assistant_id = os.getenv("VAPI_ASSISTANT_ID")
    phone_number_id = os.getenv("VAPI_PHONE_NUMBER_ID")

    if not assistant_id or not phone_number_id:
        print("\nVapi calling is not configured yet.")
        print("Add these settings to your .env file:")
        print("VAPI_ASSISTANT_ID=your_assistant_id")
        print("VAPI_PHONE_NUMBER_ID=your_phone_number_id")
        print("\nNo call was placed.")
        return

    # 3. Confirm before initiating a real outbound call
    print("\nCall details:")
    print(f"User ID: {user_id}")
    print(f"Order ID: {order_id}")
    print(f"Phone number: {customer_number}")

    confirmation = input(
        "\nInitiate a real phone call? Type YES to continue: "
    ).strip()

    if confirmation != "YES":
        print("Call cancelled. No call was placed.")
        return

    # 4. Initiate the call through Vapi
    try:
        print("\nRequesting outbound call from Vapi...")

        call_result = initiate_outbound_call(
            assistant_id=assistant_id,
            phone_number_id=phone_number_id,
            customer_number=customer_number,
        )

        call_id = call_result.get("id", "Unknown")
        print("Vapi accepted the call request.")
        print(f"Call ID: {call_id}")
        print("Check your Vapi dashboard for call status.")

    except Exception as exc:
        print(f"\nCould not initiate the call: {exc}")


if __name__ == "__main__":
    main()
