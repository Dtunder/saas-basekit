import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from src.stripe_integration import webhook_handler
from src.config import STRIPE_SECRET_KEY
import stripe

app = FastAPI(title="SaaS BaseKit API")

@app.post("/webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    # Normally we'd use endpoint secret, here using STRIPE_SECRET_KEY or a mock
    endpoint_secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "whsec_mock")

    result = webhook_handler(payload, sig_header, endpoint_secret)

    if result.get("success"):
        return JSONResponse(content={"status": "success"})
    else:
        return JSONResponse(status_code=400, content={"error": result.get("error")})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
