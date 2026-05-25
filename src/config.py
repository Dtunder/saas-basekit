import os
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]
STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "default_stripe_secret")
STRIPE_PRICE_ID = os.environ.get("STRIPE_PRICE_ID", "default_price_id")
DATABASE_PATH = os.environ.get("DATABASE_PATH", "saas_basekit.db")
STRIPE_MOCK = os.environ.get("STRIPE_MOCK", "false").lower() == "true"
