from src.config import STRIPE_SECRET_KEY, STRIPE_PRICE_ID, STRIPE_MOCK
from src.database import update_subscription

def create_checkout_session(email: str, plan: str) -> str:
    import src.config
    if src.config.STRIPE_MOCK:
        # Return a fake URL to bypass SDK call in tests
        return f"https://mock.stripe.com/checkout?email={email}&plan={plan}"

    # Normally we would use plan to map to a specific price_id, but here we just use the default
    price_id = STRIPE_PRICE_ID

    import stripe
    stripe.api_key = STRIPE_SECRET_KEY

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price': price_id,
                'quantity': 1,
            }],
            mode='subscription',
            customer_email=email,
            success_url='http://localhost:8501/?session_id={CHECKOUT_SESSION_ID}&success=true',
            cancel_url='http://localhost:8501/?cancel=true',
        )
        return session.url
    except Exception as e:
        return ""

def webhook_handler(payload: bytes, sig_header: str, endpoint_secret: str) -> dict:
    if STRIPE_MOCK:
        # Mock successful handling
        return {"success": True}

    import stripe
    stripe.api_key = STRIPE_SECRET_KEY

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError as e:
        # Invalid payload
        return {"success": False, "error": "Invalid payload"}
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        return {"success": False, "error": "Invalid signature"}

    # Handle the checkout.session.completed event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        customer_email = session.get('customer_email')

        if customer_email:
            # Upgrade the user's subscription in the database
            update_subscription(customer_email, 'premium')

    return {"success": True}
