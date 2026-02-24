from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.v1.auth import schema, service
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register")
def register(user: schema.UserCreate, db: Session = Depends(get_db)):
    try:
        new_user = service.create_user(db, user)
        # Parse output data cleanly
        user_data = schema.UserResponseData.model_validate(new_user)
        return success_response(message="User registered successfully", data=user_data.model_dump())
    except HTTPException as e:
        # Re-raising expected exceptions (e.g. Email already registered)
        raise HTTPException(
            status_code=e.status_code, 
            detail=error_response(message=e.detail)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response(message="Registration failed", details=str(e))
        )

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = service.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_response(message="Incorrect email or password"),
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=service.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = service.create_access_token(
        data={"sub": str(user.email), "id": user.id}, 
        expires_delta=access_token_expires
    )
    
    return success_response(
        message="Login successful", 
        data={"access_token": access_token, "token_type": "bearer"}
    )
