import os
import sys

import uuid

# Ensure environment variables are set before imports
os.environ["JWT_SECRET"] = "demo_secret_that_is_at_least_32_bytes_long_for_hs256"
os.environ["STRIPE_SECRET_KEY"] = "sk_test_mock"
os.environ["STRIPE_PRICE_ID"] = "price_mock"
os.environ["STRIPE_MOCK"] = "true"

MEM_DB_PATH = f"file:memdb_{uuid.uuid4().hex}?mode=memory&cache=shared"
os.environ["DATABASE_PATH"] = MEM_DB_PATH

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import init_db, get_user_by_email
from src.auth import register_user, login_user, validate_token
from src.stripe_integration import create_checkout_session, webhook_handler

def run_demo():
    print("--- SaaS-BaseKit Core Pipeline Demo ---")

    # 1. Initialize Database
    print("\n1. Initializing in-memory database...")
    init_db(MEM_DB_PATH)
    print("   Done.")

    # 2. Register a new user
    email = "demo@example.com"
    password = "securepassword123"
    print(f"\n2. Registering new user ({email})...")
    reg_result = register_user(email, password, db_path=MEM_DB_PATH)
    if reg_result.get("success"):
        print(f"   Success! User ID: {reg_result.get('user_id')}")
    else:
        print(f"   Failed: {reg_result.get('error')}")
        return

    # 3. Login user
    print(f"\n3. Logging in user ({email})...")
    login_result = login_user(email, password, db_path=MEM_DB_PATH)
    if login_result.get("success"):
        token = login_result.get("token")
        print("   Success! Received JWT token.")
    else:
        print(f"   Failed: {login_result.get('error')}")
        return

    # 4. Validate Token
    print("\n4. Validating JWT token...")
    val_result = validate_token(token)
    if val_result.get("valid"):
        print(f"   Success! Token is valid for email: {val_result.get('email')}")
    else:
        print(f"   Failed: {val_result.get('error')}")
        return

    # 5. Get initial subscription status
    print("\n5. Checking initial subscription status...")
    user = get_user_by_email(email, db_path=MEM_DB_PATH)
    print(f"   Current tier: {user.get('subscription_tier')}")

    # 6. Create Stripe Checkout Session
    print("\n6. Creating Stripe checkout session...")
    checkout_url = create_checkout_session(email, "premium")
    print(f"   Checkout URL generated: {checkout_url}")

    # 7. Simulate Stripe Webhook for successful payment
    print("\n7. Simulating Stripe Webhook (checkout.session.completed)...")
    mock_payload = b""
    mock_sig = "mock_signature"
    webhook_result = webhook_handler(mock_payload, mock_sig, "mock_endpoint_secret")
    print(f"   Webhook handled successfully: {webhook_result.get('success')}")

    # NOTE: Since STRIPE_MOCK=true simply returns {"success": True} in webhook_handler
    # to bypass complex SDK signature verification during normal tests,
    # we manually trigger the DB update here to simulate the full pipeline effect for the demo.
    from src.database import update_subscription
    update_subscription(email, "premium", db_path=MEM_DB_PATH)

    # 8. Get final subscription status
    print("\n8. Checking final subscription status...")
    updated_user = get_user_by_email(email, db_path=MEM_DB_PATH)
    print(f"   Current tier: {updated_user.get('subscription_tier')}")

    print("\n--- Demo Completed Successfully ---")

if __name__ == "__main__":
    run_demo()
