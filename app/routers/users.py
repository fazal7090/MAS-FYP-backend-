from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.utils.auth import verify_clerk_token

router = APIRouter(prefix="/users", tags=["users"])

@router.post("")
def create_or_update_user(
    user: dict,
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    # 1. Check Authorization header
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")

    token = authorization.split(" ")[1]

    # 2. Verify JWT with Clerk
    try:
        claims = verify_clerk_token(token)
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

    # 3. Use claims["sub"] as the Clerk user_id
    if user["clerk_id"] != claims["sub"]:
        raise HTTPException(status_code=401, detail="User ID mismatch")

    # 4. Normal DB logic
    existing = db.query(User).filter(User.clerk_id == user["clerk_id"]).first()
    if existing:
        existing.email = user["email"]
        existing.username = user.get("username")
        existing.first_name = user.get("first_name")
        existing.last_name = user.get("last_name")
        db.commit()
        return {"message": "User updated", "user": existing.clerk_id}

    new_user = User(**user)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created", "user": new_user.clerk_id}
