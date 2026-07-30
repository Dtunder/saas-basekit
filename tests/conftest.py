import os

# Seed environment variables for testing before imports
os.environ["JWT_SECRET"] = "test_secret_that_is_at_least_32_bytes_long_for_hs256"
os.environ["STRIPE_SECRET_KEY"] = "test_stripe_secret"
os.environ["STRIPE_PRICE_ID"] = "test_price_id"
os.environ["DATABASE_PATH"] = ":memory:"
os.environ["STRIPE_MOCK"] = "true"
