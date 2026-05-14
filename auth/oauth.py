from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from auth.jwt_handler import verify_token

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/users/login"
)


def get_current_user(token: str = Depends(oauth2_scheme)):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = verify_token(token, credentials_exception)

    return {
        "email": payload.get("sub"),
        "user_id": payload.get("user_id")
    }