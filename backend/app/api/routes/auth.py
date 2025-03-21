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
# We also include bcrypt for backward compatibility if needed
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")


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
    Supports both pbkdf2_sha256 and bcrypt (for backward compatibility).
    CryptContext automatically detects the scheme from the hash prefix.
    """
    try:
        result = pwd_context.verify(plain_password, hashed_password)
        return result
    except Exception as e:
        print(f"[PASSWORD_VERIFY] ❌ EXCEPTION: {type(e).__name__}: {str(e)}")
        hash_prefix = hashed_password[:50] + "..." if hashed_password and len(hashed_password) > 50 else (hashed_password or 'None')
        print(f"[PASSWORD_VERIFY] Hash prefix: {hash_prefix}")
        logger.error(f"Password verification exception: {type(e).__name__}: {str(e)}")
        logger.debug(f"Hash prefix: {hashed_password[:20] if hashed_password else 'None'}...")
        raise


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
    print(f"[REGISTER] ========== REGISTRATION STARTED ==========")
    print(f"[REGISTER] Function called successfully")
    print(f"[REGISTER] Username: {user_data.username}")
    print(f"[REGISTER] Email: {user_data.email}")
    print(f"[REGISTER] Password length: {len(user_data.password)} characters")
    logger.info(f"[REGISTER] Starting registration for username: {user_data.username}, email: {user_data.email}")
    
    try:
        
        # Step 1: Check if user exists
        print(f"[REGISTER] Step 1: Checking if username '{user_data.username}' already exists...")
        try:
            existing_user = db.query(User).filter(User.username == user_data.username).first()
            if existing_user:
                print(f"[REGISTER] ❌ ERROR: Username '{user_data.username}' already exists!")
                logger.warning(f"Registration failed: username {user_data.username} already exists")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
            print(f"[REGISTER] ✓ Username '{user_data.username}' is available")
        except HTTPException:
            raise
        except Exception as e:
            print(f"[REGISTER] ❌ ERROR checking username: {type(e).__name__}: {str(e)}")
            logger.error(f"Error checking existing username: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error checking username: {type(e).__name__}: {str(e)}"
            )
        
        print(f"[REGISTER] Step 2: Checking if email '{user_data.email}' already exists...")
        try:
            existing_email = db.query(User).filter(User.email == user_data.email).first()
            if existing_email:
                print(f"[REGISTER] ❌ ERROR: Email '{user_data.email}' already exists!")
                logger.warning(f"Registration failed: email {user_data.email} already exists")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
            print(f"[REGISTER] ✓ Email '{user_data.email}' is available")
        except HTTPException:
            raise
        except Exception as e:
            print(f"[REGISTER] ❌ ERROR checking email: {type(e).__name__}: {str(e)}")
            logger.error(f"Error checking existing email: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error checking email: {type(e).__name__}: {str(e)}"
            )
        
        # Step 3: Hash password (get_password_hash now handles 72-byte limit automatically)
        print(f"[REGISTER] Step 3: Hashing password (length: {len(user_data.password)} chars)...")
        logger.info("Hashing password...")
        try:
            hashed_password = get_password_hash(user_data.password)
            hash_prefix = hashed_password[:30] + "..." if len(hashed_password) > 30 else hashed_password
            print(f"[REGISTER] ✓ Password hashed successfully (hash prefix: {hash_prefix})")
            logger.info("Password hashed successfully")
        except Exception as e:
            print(f"[REGISTER] ❌ ERROR hashing password: {type(e).__name__}: {str(e)}")
            logger.error(f"Password hashing failed: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Password hashing failed: {type(e).__name__}: {str(e)}"
            )
        
        # Step 4: Create user object
        print(f"[REGISTER] Step 4: Creating User object...")
        logger.info("Creating user object...")
        try:
            db_user = User(
                username=user_data.username,
                email=user_data.email,
                hashed_password=hashed_password
            )
            print(f"[REGISTER] ✓ User object created in memory")
        except Exception as e:
            print(f"[REGISTER] ❌ ERROR creating User object: {type(e).__name__}: {str(e)}")
            logger.error(f"Error creating User object: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error creating user object: {type(e).__name__}: {str(e)}"
            )
        
        # Step 5: Save to database
        print(f"[REGISTER] Step 5: Saving user to database...")
        try:
            logger.info("Adding user to database session...")
            db.add(db_user)
            print(f"[REGISTER] User added to session, committing...")
            logger.info("Committing to database...")
            db.commit()
            print(f"[REGISTER] Commit successful, refreshing user object...")
            logger.info("Refreshing user object...")
            db.refresh(db_user)
            print(f"[REGISTER] ========== REGISTRATION SUCCESS ==========")
            print(f"[REGISTER] User ID: {db_user.id}")
            print(f"[REGISTER] Username: {db_user.username}")
            print(f"[REGISTER] Email: {db_user.email}")
            print(f"[REGISTER] Created at: {db_user.created_at}")
            logger.info(f"User created successfully with ID: {db_user.id}, created_at: {db_user.created_at}")
        except IntegrityError as e:
            db.rollback()
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
            print(f"[REGISTER] ❌ DATABASE INTEGRITY ERROR: {error_msg}")
            logger.error(f"Database integrity error during registration: {error_msg}")
            
            # Check what constraint was violated
            if "username" in error_msg.lower() or "users_username" in error_msg.lower():
                print(f"[REGISTER] ❌ Username constraint violated")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
            elif "email" in error_msg.lower() or "users_email" in error_msg.lower():
                print(f"[REGISTER] ❌ Email constraint violated")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
            else:
                print(f"[REGISTER] ❌ Unknown constraint violation")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Registration failed due to duplicate data: {error_msg}"
                )
        except Exception as e:
            db.rollback()
            print(f"[REGISTER] ❌ DATABASE ERROR: {type(e).__name__}: {str(e)}")
            logger.error(f"Database error during registration: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {type(e).__name__}: {str(e)}"
            )
        
        # Step 6: Return response - FastAPI will serialize using UserResponse model
        return db_user
            
    except HTTPException as http_ex:
        # Re-raise HTTP exceptions as-is (but rollback first if needed)
        print(f"[REGISTER] ❌ HTTPException raised: {http_ex.status_code} - {http_ex.detail}")
        try:
            db.rollback()
        except Exception:
            pass  # Ignore rollback errors if transaction already committed/failed
        raise
    except Exception as e:
        # Catch-all for any unexpected errors
        print(f"[REGISTER] ❌ ========== UNEXPECTED ERROR ==========")
        print(f"[REGISTER] Error type: {type(e).__name__}")
        print(f"[REGISTER] Error message: {str(e)}")
        print(f"[REGISTER] ==========================================")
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
    print(f"[LOGIN] ========== LOGIN ATTEMPT ==========")
    print(f"[LOGIN] Username: {form_data.username}")
    print(f"[LOGIN] Password length: {len(form_data.password)} characters")
    logger.info(f"Login attempt for username: {form_data.username}")
    
    print(f"[LOGIN] Step 1: Looking up user in database...")
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user:
        print(f"[LOGIN] ❌ ERROR: User '{form_data.username}' not found in database")
        logger.warning(f"Login failed: User '{form_data.username}' not found")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    print(f"[LOGIN] ✓ User found: ID={user.id}, email={user.email}")
    
    # Verify password
    print(f"[LOGIN] Step 2: Verifying password...")
    hash_prefix = user.hashed_password[:30] + "..." if len(user.hashed_password) > 30 else user.hashed_password
    print(f"[LOGIN] Stored hash prefix: {hash_prefix}")
    try:
        password_valid = verify_password(form_data.password, user.hashed_password)
        print(f"[LOGIN] Password verification result: {password_valid}")
        logger.info(f"Password verification result: {password_valid}")
    except Exception as e:
        print(f"[LOGIN] ❌ ERROR during password verification: {type(e).__name__}: {str(e)}")
        logger.error(f"Password verification error: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not password_valid:
        print(f"[LOGIN] ❌ ERROR: Invalid password for user '{form_data.username}'")
        logger.warning(f"Login failed: Invalid password for user '{form_data.username}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    print(f"[LOGIN] Step 3: Creating access token...")
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    token_prefix = access_token[:30] + "..." if len(access_token) > 30 else access_token
    print(f"[LOGIN] ✓ Access token created (prefix: {token_prefix})")
    print(f"[LOGIN] ========== LOGIN SUCCESS ==========")
    print(f"[LOGIN] User: {user.username} (ID: {user.id})")
    logger.info(f"Login successful for user '{form_data.username}'")
    return {"access_token": access_token, "token_type": "bearer"}

