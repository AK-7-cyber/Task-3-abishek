from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from security import hash_password, verify_password, create_access_token
from auth import get_current_user
import models
import schemas

router = APIRouter(tags=["Auth"])


@router.post("/register", response_model=schemas.UserOut, status_code=201, summary="Register a new user")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """The 'Front Door' — hashes the password with Argon2id before it ever touches the database."""
    db_user = models.User(
        name=user.name,
        email=user.email,
        hashed_password=hash_password(user.password),
    )
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=f"A user with email '{user.email}' already exists")
    db.refresh(db_user)
    return db_user


@router.post("/login", response_model=schemas.Token, summary="Log in and receive a JWT")
def login(credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    """The 'VIP Wristband' issuer — verifies credentials once, then hands back a JWT."""
    user = db.query(models.User).filter(models.User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.hashed_password):
        # Same error for "no such user" and "wrong password" — don't reveal which one it was
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    token = create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserOut, summary="Get the logged-in user (PROTECTED route)")
def read_current_user(current_user: models.User = Depends(get_current_user)):
    """This route is unreachable without a valid Bearer token — the dependency guards it."""
    return current_user
