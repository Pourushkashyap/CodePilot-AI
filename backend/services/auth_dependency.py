# services/auth_dependency.py
from fastapi import Header, HTTPException

from services.security import decode_access_token
from services.user_store import get_user_by_id
from config import DATABASE_PATH


def get_current_user(authorization: str = Header(...)) -> dict:
    """
    Reads "Authorization: Bearer <token>" header, validates it,
    and returns the current user's dict ({user_id, email}).
    Raises 401 if missing/invalid/expired.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format.")

    token = authorization.removeprefix("Bearer ").strip()

    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")

    user_id = payload.get("sub")
    user = get_user_by_id(DATABASE_PATH, user_id)

    if user is None:
        raise HTTPException(status_code=401, detail="User no longer exists.")

    return user