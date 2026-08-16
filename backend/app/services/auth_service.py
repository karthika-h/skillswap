from sqlalchemy.orm import Session as DBSession
from app.models.user import User
from app.models.profile import Profile
from app.schemas.auth import SignupRequest, LoginRequest, Token
from app.core.security import hash_password, verify_password, create_access_token
from app.core.exceptions import APIError
from fastapi import status


def signup(db: DBSession, signup_data: SignupRequest) -> Token:
    """Register a new student user and create their initial profile."""
    # Check for existing email
    normalized_email = signup_data.email.lower().strip()
    existing_user = db.query(User).filter(User.email == normalized_email).first()
    if existing_user:
        raise APIError(
            message="An account with this email already exists.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    # Create user
    new_user = User(
        email=normalized_email,
        hashed_password=hash_password(signup_data.password)
    )
    db.add(new_user)
    db.flush()

    # Create associated profile
    new_profile = Profile(
        user_id=new_user.id,
        full_name=signup_data.full_name.strip(),
        points=10  # Welcome points
    )
    db.add(new_profile)
    db.commit()
    db.refresh(new_user)
    db.refresh(new_profile)

    # Generate JWT token
    access_token = create_access_token(subject=str(new_user.id))
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=new_user.id,
        profile_id=new_profile.id,
        email=new_user.email,
        full_name=new_profile.full_name
    )


def login(db: DBSession, login_data: LoginRequest) -> Token:
    """Authenticate student credentials and return a signed JWT token."""
    normalized_email = login_data.email.lower().strip()
    user = db.query(User).filter(User.email == normalized_email).first()
    
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise APIError(
            message="Invalid email or password.",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    if not user.profile:
        # Auto-create profile if missing
        profile = Profile(user_id=user.id, full_name="Student", points=0)
        db.add(profile)
        db.commit()
        db.refresh(user)

    access_token = create_access_token(subject=str(user.id))
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        profile_id=user.profile.id,
        email=user.email,
        full_name=user.profile.full_name
    )
