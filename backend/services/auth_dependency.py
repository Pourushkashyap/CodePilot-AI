from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services.security import decode_access_token
from services.user_store import get_user_by_id

bearer_scheme = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> dict:
    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")
    user = get_user_by_id(payload.get("sub"))
    if user is None:
        raise HTTPException(status_code=401, detail="User no longer exists.")
    return user