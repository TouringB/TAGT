from bcrypt import hashpw, gensalt, checkpw
from jose import jwt
from pydantic_settings import BaseSettings, SettingsConfigDict
from datetime import timedelta, timezone, datetime
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

class Settings(BaseSettings):
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    model_config = SettingsConfigDict(
        env_file = ".env",
        extra="ignore"
    )

settings = Settings()

security = HTTPBearer()

# Password encryption and verification functions
def hash_password(password: str) -> str:
    """Hash a password for storing."""

    salt = gensalt()
    hashed = hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a stored password against one provided by user."""

    return checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# Token generation and verification functions

def create_access_token(data: dict) -> str:
    """Create a JWT access token."""

    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

# def get_current_user(token: str):
#     """Decode the JWT token and return the current user."""
#     try:
#         payload = jwt.decode(token, settings.secret_key, algorithms=settings.algorithm)
#         username: str = payload.get("sub")
#         if username is None:
#             raise ValueError("Invalid token")
#         return username
#     except Exception as e:
#         raise ValueError("Invalid token") from e

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """ Decode the JWT token and return the current username. Also written by ChatGPT """
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=settings.algorithm)

        username: str = payload.get("sub")

        if username is None:
            raise ValueError("Invalid token")

        return username

    except Exception as e:
        raise ValueError("Invalid token") from e