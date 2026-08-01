# services/auth_dependency.py
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from services.security import decode_access_token
from services.user_store import get_user_by_id
from config import DATABASE_PATH

bearer_scheme = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> dict:
    token = credentials.credentials

    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")

    user_id = payload.get("sub")
    user = get_user_by_id(DATABASE_PATH, user_id)

    if user is None:
        raise HTTPException(status_code=401, detail="User no longer exists.")

    return user