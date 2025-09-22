# bill_service.py
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import uvicorn

app = FastAPI(title="Bill Receiver Service")

# Optional: define Pydantic models to validate incoming bill structure.
class BillLine(BaseModel):
    name: str
    quantity: int
    price: float
    subtotal: float

class UserInfo(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    # you can add other fields if your main app sends them

class BillPayload(BaseModel):
    user: Optional[UserInfo] = Field(default_factory=dict)
    # The original code sometimes sends `cart` as a dict keyed by name with {price,quantity}
    # so accept `cart` as more flexible type (dict or list). We'll accept both forms:
    cart: Optional[Dict[str, Any]] = Field(default_factory=dict)
    # Keep container for backwards/forwards compatibility with any extra top-level keys
    extras: Optional[Dict[str, Any]] = Field(default_factory=dict)

    class Config:
        extra = "allow"

@app.post("/bill")
async def receive_bill(payload: BillPayload):
    """
    Endpoint to receive a bill payload. Prints it to stdout (so Render's log shows it),
    and returns {"success": true, "message": "Bill received successfully"}.
    """
    # Print to console for verification (Render logs will show this)
    print("=== Received bill payload ===")
    # print JSON-friendly representation
    try:
        # Use .dict() to get Pydantic-parsed object for nicer printing
        print(payload.dict())
    except Exception as e:
        # fallback to raw print of request
        print("Failed to print via pydantic:", str(e))
    print("============================")

    # Basic sanity check: ensure at least there is a cart or user info
    if not payload.cart and not (payload.user and (payload.user.name or payload.user.phone or payload.user.address)):
        # still accept, but return a helpful HTTP 400 if you want strictness
        # For now, return success to match the original "best-effort" approach:
        return {"success": True, "message": "Bill received successfully (empty payload)."}

    # (Optional) Here you could persist to DB, send to webhook, etc.

    return {"success": True, "message": "Bill received successfully"}

# Optional: simple health check
@app.get("/health")
async def health():
    return {"status": "ok"}

# If running locally for quick tests:
if __name__ == "__main__":
    uvicorn.run("bill_service:app", host="0.0.0.0", port=8000, reload=True)
