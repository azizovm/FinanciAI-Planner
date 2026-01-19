from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from src.db.session import get_db
from src.db.models import User, UserProfile
from src.api.schemas.user_schema import CreateUser, LoginUser
from src.security.auth import auth_service
from src.api.schemas.token_schema import Token

router = APIRouter()

@router.post("/signup", status_code= status.HTTP_201_CREATED)
def signup(user_data: CreateUser, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail= "Email is already registered"
        )

    hashed_pwd = auth_service.get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_pwd,
        full_name=user_data.full_name,
    )

    db.add(new_user)
    db.flush()

    new_user_profile = UserProfile(
        user_id=new_user.id,
    )

    db.add(new_user_profile)
    db.commit()
    db.refresh(new_user)

    return {"user_id": new_user.id}

@router.post("/login", response_model=Token)
def login(login_data: LoginUser, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.email == login_data.email).first()

        if not user or not auth_service.verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token_data = {"sub": str(user.id)}
        access_token = auth_service.create_access_token(data=token_data)

        user_name = user.full_name or user.email

        return Token(
            access_token=access_token,
            token_type="bearer",
            user_id=user.id,
            user_name=user_name,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))