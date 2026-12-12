# dependencies.py
from fastapi import Header, HTTPException, Depends, Request
from sqlalchemy.orm import Session
from db.connect import get_db
from db import crud
from grpc_service.client import get_similar_articles

def get_current_user(
    request: Request,
    x_user_id: int | None = Header(default=None),
    db: Session = Depends(get_db),
):
    """
    Получение текущего пользователя:
    REST API — через заголовок X-User-Id;
    HTML — через сессию.
    """

    user_id = x_user_id

    if user_id is None:
        user_id = request.session.get("user_id")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Необходимо авторизоваться"
        )

    try:
        user = crud.get_user_by_id(db, user_id)
    except LookupError as e:
        raise HTTPException(status_code=401, detail=str(e))

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Пользователь деактивирован"
        )

    return user

def get_web_user(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if user_id is None:
        return None

    try:
        user = crud.get_user_by_id(db, user_id)
    except LookupError:
        return None

    if not user.is_active:
        return None

    return user

def require_admin(user=Depends(get_current_user)):
    """Проверка роли admin. Используется как зависимость в эндпоинтах."""
    if user.role.role_name != "admin":
        raise HTTPException(status_code=403, detail="Требуется роль admin")
    return user

def get_recommender():
    """FastAPI-зависимость: клиент gRPC-сервиса рекомендаций."""
    return get_similar_articles