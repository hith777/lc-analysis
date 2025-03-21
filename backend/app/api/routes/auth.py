from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.db.database import get_db
from app.schemas.user import UserCreate, UserResponse, Token
from app.models.user import User
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from pydantic_settings import BaseSettings
import logging

logger = logging.getLogger(__name__)

# Initialize password context using pbkdf2_sha256 instead of bcrypt
# pbkdf2_sha256 doesn't have the 72-byte limit and works with passwords of any length
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


class Settings(BaseSettings):
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra fields from .env file


settings = Settings()

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login", auto_error=False)


def verify_password(plain_password, hashed_password):
    """
    Verify a password against a hash.
    Uses pbkdf2_sha256 which works with passwords of any length.
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    """
    Hash a password using pbkdf2_sha256.
    This method works with passwords of any length - no 72-byte limit!
    Much simpler than bcrypt and just as secure.
    """
    # pbkdf2_sha256 can handle passwords of any length, so we just hash directly
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if not token:
        raise credentials_exception
    
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    except Exception as e:
        # Log unexpected errors but still return 401
        raise credentials_exception
    
    try:
        user = db.query(User).filter(User.username == username).first()
        if user is None:
            raise credentials_exception
        return user
    except Exception as e:
        # If database query fails, log it but return 401 to avoid exposing internal errors
        raise credentials_exception


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    Returns UserResponse on success, or detailed error message on failure.
    """
    # Log immediately to verify the function is being called
    print(f"[REGISTER] Starting registration for: {user_data.username}")
    logger.info(f"[REGISTER] Starting registration for username: {user_data.username}, email: {user_data.email}")
    
    try:
        
        # Step 1: Check if user exists
        try:
            existing_user = db.query(User).filter(User.username == user_data.username).first()
            if existing_user:
                logger.warning(f"Registration failed: username {user_data.username} already exists")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error checking existing username: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error checking username: {type(e).__name__}: {str(e)}"
            )
        
        try:
            existing_email = db.query(User).filter(User.email == user_data.email).first()
            if existing_email:
                logger.warning(f"Registration failed: email {user_data.email} already exists")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error checking existing email: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error checking email: {type(e).__name__}: {str(e)}"
            )
        
        # Step 2: Hash password (get_password_hash now handles 72-byte limit automatically)
        logger.info("Hashing password...")
        try:
            hashed_password = get_password_hash(user_data.password)
            logger.info("Password hashed successfully")
        except Exception as e:
            logger.error(f"Password hashing failed: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Password hashing failed: {type(e).__name__}: {str(e)}"
            )
        
        # Step 3: Create user object
        logger.info("Creating user object...")
        try:
            db_user = User(
                username=user_data.username,
                email=user_data.email,
                hashed_password=hashed_password
            )
        except Exception as e:
            logger.error(f"Error creating User object: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error creating user object: {type(e).__name__}: {str(e)}"
            )
        
        # Step 4: Save to database
        try:
            logger.info("Adding user to database session...")
            db.add(db_user)
            logger.info("Committing to database...")
            db.commit()
            logger.info("Refreshing user object...")
            db.refresh(db_user)
            logger.info(f"User created successfully with ID: {db_user.id}, created_at: {db_user.created_at}")
        except IntegrityError as e:
            db.rollback()
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
            logger.error(f"Database integrity error during registration: {error_msg}")
            
            # Check what constraint was violated
            if "username" in error_msg.lower() or "users_username" in error_msg.lower():
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
            elif "email" in error_msg.lower() or "users_email" in error_msg.lower():
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Registration failed due to duplicate data: {error_msg}"
                )
        except Exception as e:
            db.rollback()
            logger.error(f"Database error during registration: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {type(e).__name__}: {str(e)}"
            )
        
        # Step 5: Return response - FastAPI will serialize using UserResponse model
        return db_user
            
    except HTTPException:
        # Re-raise HTTP exceptions as-is (but rollback first if needed)
        try:
            db.rollback()
        except Exception:
            pass  # Ignore rollback errors if transaction already committed/failed
        raise
    except Exception as e:
        # Catch-all for any unexpected errors
        try:
            db.rollback()
        except Exception:
            pass
        error_type = type(e).__name__
        error_message = str(e)
        logger.error(f"Unexpected error during registration: {error_type}: {error_message}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration error: {error_type}: {error_message}"
        )


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

