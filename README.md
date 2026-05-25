# SaaS-BaseKit MVP

A production-ready SaaS starter template using Streamlit for the frontend, FastAPI for handling webhooks, SQLite for a simple yet effective database, and Stripe for payments.

## Features
- **JWT Authentication:** Secure user authentication using bcrypt for password hashing and python-jwt for token management.
- **Streamlit Frontend:** A multi-page application with Login, Register, Protected Dashboard, and Pricing pages.
- **FastAPI Backend:** Handles Stripe webhooks cleanly.
- **Stripe Integration:** Provides checkout sessions and subscription upgrades.
- **Mock Mode:** Easily bypass Stripe SDK calls during testing.

## Installation

1. Clone the repository.
2. Install the requirements:
```bash
pip install -r requirements.txt
```

## Running the App

### Frontend (Streamlit)
To start the Streamlit application:
```bash
streamlit run app.py
```

### Backend (FastAPI)
To start the FastAPI server for webhooks:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Testing
Run tests using pytest:
```bash
python -m pytest tests/
```

## Environment Variables
The application requires certain environment variables. Copy the `.env.example` file to `.env` and configure as needed.

- `JWT_SECRET`: Secret key for signing JWTs. Must be at least 32 bytes for HS256 algorithm.
- `STRIPE_SECRET_KEY`: Your Stripe secret API key.
- `STRIPE_PRICE_ID`: The Stripe price ID for the subscription tier.
- `DATABASE_PATH`: Path to the SQLite database. Defaults to `saas_basekit.db` or `:memory:` during testing.
- `STRIPE_MOCK`: Set to `true` to return fake URLs and bypass SDK calls during tests, enabling isolated offline testing without Stripe network requests.

*Other potential mock flags used in tests:*
- `MOCK_LLM`, `USE_MOCK_MODEL`, `MOCK_DATA` can be integrated similarly as boolean string comparisons via os.environ if needed later.
