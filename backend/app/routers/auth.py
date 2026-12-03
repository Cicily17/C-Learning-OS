from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import create_access_token, get_current_user, hash_password, verify_password
from ..database import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=schemas.Token)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    """校园身份注册。学号作为系统内唯一账号，姓名 + 学号 + 密码登录。"""
    sid = payload.student_id.strip()
    if db.query(models.User).filter(models.User.student_id == sid).first():
        raise HTTPException(status_code=400, detail="该学号已注册，请直接登录")
    # 兼容旧账号：username 用学号作为唯一键
    if db.query(models.User).filter(models.User.username == sid).first():
        raise HTTPException(status_code=400, detail="该学号已注册，请直接登录")

    user = models.User(
        username=sid,
        student_id=sid,
        real_name=payload.real_name.strip(),
        school=payload.school.strip(),
        major=payload.major.strip(),
        class_name=payload.class_name.strip(),
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return schemas.Token(access_token=create_access_token(user.id), user=user)


@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(
        models.User.student_id == payload.student_id.strip(),
    ).first()
    if not user or (user.real_name or "").strip() != payload.real_name.strip():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="姓名或学号不正确")
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码不正确")
    if user.status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号不可用，请联系管理员")
    return schemas.Token(access_token=create_access_token(user.id), user=user)


@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user
