from sqlalchemy.orm import Session
from database.models import User
from auth.hashing import Hash
from auth.jwt_handler import create_access_token
from fastapi import HTTPException, status
from schemas.auth_schema import UserCreate, UserLogin

class AuthService:
    @staticmethod
    def register_user(user_data: UserCreate, db: Session):
        """Register a new user"""
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Create new user
        hashed_password = Hash.bcrypt(user_data.password)
        new_user = User(
            name=user_data.name,
            email=user_data.email,
            password=hashed_password
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "User registered successfully",
            "user": {
                "id": new_user.id,
                "name": new_user.name,
                "email": new_user.email
            }
        }

    @staticmethod
    def authenticate_user(login_data: UserLogin, db: Session):
        """Authenticate user and return access token"""
        user = db.query(User).filter(User.email == login_data.email).first()

        if not user or not Hash.verify(login_data.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Create access token
        access_token = create_access_token(
            data={"sub": user.email, "user_id": user.id}
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email
            }
        }

    @staticmethod
    def get_user_profile(user_email: str, db: Session):
        """Get user profile by email"""
        user = db.query(User).filter(User.email == user_email).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "created_at": user.created_at
        }

    @staticmethod
    def update_user_profile(user_email: str, update_data: dict, db: Session):
        """Update user profile"""
        user = db.query(User).filter(User.email == user_email).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Update fields
        if not update_data:
            raise HTTPException(
                 status_code=status.HTTP_400_BAD_REQUEST,
                 detail="No update data provided"
    )

        for key, value in update_data.items():
            if hasattr(user, key) and key != "password":
                setattr(user, key, value)

        db.commit()
        db.refresh(user)

        return {
            "message": "Profile updated successfully",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "created_at": user.created_at
            }
        }