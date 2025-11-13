# app/api/auth.py
import os
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token, decode_token
from app.utils.auth_bypass import optional_user

router = APIRouter(tags=["Auth"])
bearer = HTTPBearer(auto_error=False)


# =====================================================
# 🧩 SCHEMAS
# =====================================================
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class Login(BaseModel):
    email: EmailStr
    password: str


# =====================================================
# 🧾 REGISTER
# =====================================================
@router.post("/register")
def register_user(p: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == p.email).first():
        raise HTTPException(status_code=400, detail="Email déjà enregistré")

    u = User(
        email=p.email,
        full_name=p.full_name,
        hashed_password=hash_password(p.password),
    )

    db.add(u)
    db.commit()
    db.refresh(u)

    return {"msg": "Utilisateur créé avec succès", "email": u.email}


# =====================================================
# 🔐 LOGIN
# =====================================================
@router.post("/login")
def login_user(p: Login, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == p.email).first()

    if not u or not verify_password(p.password, u.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Identifiants invalides")

    token = create_access_token(subject=str(u.id))
    return {
        "access_token": token,
        "token_type": "bearer",
        "plan": u.plan.value if hasattr(u, "plan") else "Free",
    }


# =====================================================
# 👤 CURRENT USER
# =====================================================
def _user_from_token(creds: HTTPAuthorizationCredentials | None, db: Session) -> User:
    if creds is None or not getattr(creds, "credentials", None):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization header manquant")

    data = decode_token(creds.credentials)
    sub = data.get("sub")
    if not isinstance(sub, str):
        raise HTTPException(status_code=401, detail="Token invalide")
    try:
        user_id = int(sub)
    except ValueError:
        raise HTTPException(status_code=401, detail="Token invalide")

    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable")

    return u


def _current_user(creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)) -> User:
    return _user_from_token(creds, db)


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if os.getenv("KONAN_TEST_MODE", "0") == "1":
        return optional_user()
    return _user_from_token(creds, db)


# =====================================================
# 👁️ ME
# =====================================================
@router.get("/me")
def me(user: User = Depends(current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "plan": user.plan.value if hasattr(user, "plan") else "Free",
    }
