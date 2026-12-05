from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User
from app.core.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    if not token:
        # Default fallback to first active doctor for demo ease if unauthenticated
        demo_doctor = db.query(User).filter(User.role == "doctor").first()
        if demo_doctor:
            return demo_doctor
        # Create a default doctor if none exists
        from app.core.security import get_password_hash
        new_doc = User(
            email="doctor@medai.org",
            full_name="د. أحمد محمود (استشاري أشعة)",
            hashed_password=get_password_hash("doctor123"),
            role="doctor",
            specialization="أشعة تشخيصية ورنين مغناطيسي",
            hospital="مستشفى القصر العيني الجامعي"
        )
        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)
        return new_doc

    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials or token expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload["sub"]
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
