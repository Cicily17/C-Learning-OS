from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import create_access_token, get_current_user, hash_password, verify_password
from ..database import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _clean(text: str | None) -> str:
    """去掉首尾空白（含全角空格），避免“多打一个空格就登不上”。"""
    return (text or "").replace("\u3000", " ").strip()


@router.post("/register", response_model=schemas.Token)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    """校园身份注册。学号作为系统内唯一账号，姓名 + 学号 + 密码登录。"""
    sid = _clean(payload.student_id)
    name = _clean(payload.real_name)
    if not sid or not name:
        raise HTTPException(status_code=400, detail="姓名和学号不能为空")
    if len(payload.password.strip()) < 6:
        raise HTTPException(status_code=400, detail="密码至少 6 位")
    if db.query(models.User).filter(models.User.student_id == sid).first():
        raise HTTPException(status_code=400, detail="该学号已注册，请直接登录")
    # 兼容旧账号：username 用学号作为唯一键
    if db.query(models.User).filter(models.User.username == sid).first():
        raise HTTPException(status_code=400, detail="该学号已注册，请直接登录")

    user = models.User(
        username=sid,
        student_id=sid,
        real_name=name,
        school=_clean(payload.school),
        major=_clean(payload.major),
        class_name=_clean(payload.class_name),
        password_hash=hash_password(payload.password.strip()),
        status="active",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # 并发注册同一学号时唯一索引会报错，回滚并给出可读提示
        db.rollback()
        raise HTTPException(status_code=400, detail="该学号已注册，请直接登录")
    db.refresh(user)
    return schemas.Token(access_token=create_access_token(user.id), user=user)


@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    sid = _clean(payload.student_id)
    name = _clean(payload.real_name)
    if not sid or not name or not payload.password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="请填写姓名、学号和密码")

    user = db.query(models.User).filter(models.User.student_id == sid).first()
    if not user:
        # 兼容早期只有 username 的账号
        user = db.query(models.User).filter(models.User.username == sid).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="该学号还没有注册，请先点右上角「注册新账号」",
        )
    if _clean(user.real_name) != name:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"姓名与学号不匹配（该学号注册的姓名是「{user.real_name}」）",
        )
    if not verify_password(payload.password.strip(), user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码不正确，请检查大小写")
    if (user.status or "active") != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号不可用，请联系管理员")
    return schemas.Token(access_token=create_access_token(user.id), user=user)


@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user
