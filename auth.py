from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import logging

logger = logging.getLogger(__name__)

security = HTTPBasic()

VALID_CREDENTIALS = {
    "admin": "admin_password_123",
    "user": "user_password_456"
}


def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    """
    Verify basic authentication credentials
    Returns username if valid, raises HTTPException otherwise
    """
    username = credentials.username
    password = credentials.password
    
    if username not in VALID_CREDENTIALS:
        logger.warning(f"Invalid username attempt: {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    
    if VALID_CREDENTIALS[username] != password:
        logger.warning(f"Invalid password attempt for user: {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    
    logger.info(f"Successful authentication for user: {username}")
    return username
