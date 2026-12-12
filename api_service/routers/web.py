from fastapi import APIRouter, Request, Depends, HTTPException, Form, Header
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from db.security import verify_password
from db.models.associations import likes
from api_service.dependencies import get_recommender, require_admin, get_current_user, get_web_user
from db.connect import get_db
from db import crud
from notification_service.producer import publish_article_event

router = APIRouter(prefix="/web", tags=["Web Interface"])

templates = Jinja2Templates(directory="api_service/templates")


@router.get("/", response_class=HTMLResponse)
def web_home(
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_web_user)
):
    articles = crud.get_all_articles(db)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "articles": articles,
            "is_admin": (
                current_user is not None
                and current_user.role.role_name == "admin"
            ),
            "user_id": current_user.user_id if current_user else None
        }
    )

@router.get("/articles/create", response_class=HTMLResponse)
def web_create_article_page(
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    tags = crud.get_all_tags(db)

    return templates.TemplateResponse(
        request=request,
        name="article_create.html",
        context={
            "admin": admin,
            "tags": tags,
            "user_id": admin.user_id
        }
    )

@router.post("/articles/create")
async def web_create_article(
    request: Request,
    article_title: str = Form(...),
    content: str = Form(...),
    tag_ids: list[int] = Form(default=[]),
    new_tag: str = Form(default=""),
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    # Если администратор указал новый тег — создаём его
    new_tag = new_tag.strip()

    if new_tag:
        try:
            created_tag = crud.create_tag(db, new_tag)
            tag_ids.append(created_tag.tag_id)
        except ValueError as e:
            tags = crud.get_all_tags(db)
            return templates.TemplateResponse(
                request=request,
                name="article_create.html",
                context={
                    "admin": admin,
                    "tags": tags,
                    "user_id": admin.user_id,
                    "error": str(e)
                },
                status_code=400
            )

    article = crud.create_article(
        db,
        article_title,
        content,
        author_id=admin.user_id,
        tag_ids=tag_ids
    )

    await publish_article_event(article.article_id)

    return RedirectResponse(
        url=f"/web/articles/{article.article_id}",
        status_code=303
    )
    
@router.get("/articles/{article_id}", response_class=HTMLResponse)
def web_article_detail(
    article_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    recommender=Depends(get_recommender)
):
    try:
        article = crud.get_article_by_id(db, article_id)
        is_liked = current_user in article.liked_by
        likes_count = len(article.liked_by)
    except (ValueError, LookupError) as e:
        raise HTTPException(404, str(e))

    all_likes_db = db.query(
        likes.c.user_id,
        likes.c.article_id
    ).all()

    likes_list = [
        {"user_id": row.user_id, "article_id": row.article_id}
        for row in all_likes_db
    ]

    similar = recommender(
        article_id,
        likes_list,
        current_user.user_id
    )

    similar_with_titles = []

    for item in similar:
        try:
            sim_art = crud.get_article_by_id(db, item["article_id"])
            similar_with_titles.append({
                "article_id": sim_art.article_id,
                "article_title": sim_art.article_title,
                "common_likers": item["score"]
            })
        except (ValueError, LookupError):
            continue

    return templates.TemplateResponse(
        request=request,
        name="article_detail.html",
        context={
            "article": article,
            "is_liked": is_liked,
            "likes_count": likes_count,
            "similar_articles": similar_with_titles,
            "is_admin": current_user.role.role_name == "admin",
            "user_id": current_user.user_id
        }
    )

@router.get("/login", response_class=HTMLResponse)
def web_login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"user_id": None}
    )

@router.post("/login")
def web_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = crud.get_user_by_username(db, username)

    if not user or not verify_password(password, user.password):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Неверный логин или пароль", "user_id": None},
            status_code=401
        )

    if not user.is_active:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Пользователь деактивирован", "user_id": None},
            status_code=403
        )

    request.session.clear()
    request.session["user_id"] = user.user_id

    return RedirectResponse(
        url="/web/",
        status_code=303
    )

@router.get("/logout")
def web_logout(request: Request):
    request.session.clear()

    return RedirectResponse(
        url="/web/login",
        status_code=303
    )

@router.get("/articles/{article_id}/edit", response_class=HTMLResponse)
def web_edit_article_page(
    article_id: int,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(require_admin)
):
    try:
        article = crud.get_article_by_id(db, article_id)
    except (ValueError, LookupError) as e:
        raise HTTPException(404, str(e))

    tags = crud.get_all_tags(db)
    selected_tag_ids = [tag.tag_id for tag in article.tags]

    return templates.TemplateResponse(
        request=request,
        name="article_edit.html",
        context={
            "article": article,
            "tags": tags,
            "selected_tag_ids": selected_tag_ids,
            "admin": admin,
            "user_id": admin.user_id
        }
    )

@router.post("/articles/{article_id}/edit")
def web_edit_article(
    article_id: int,
    request: Request,
    article_title: str = Form(...),
    content: str = Form(...),
    tag_ids: list[int] = Form(default=[]),
    new_tag: str = Form(default=""),
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    article = crud.get_article_by_id(db, article_id)

    old_tag_ids = {tag.tag_id for tag in article.tags}

    new_tag = new_tag.strip()

    if new_tag:
        try:
            created_tag = crud.create_tag(db, new_tag)
            tag_ids.append(created_tag.tag_id)
        except ValueError as e:
            tags = crud.get_all_tags(db)
            return templates.TemplateResponse(
                request=request,
                name="article_edit.html",
                context={
                    "article": article,
                    "tags": tags,
                    "selected_tag_ids": old_tag_ids,
                    "admin": admin,
                    "user_id": admin.user_id,
                    "error": str(e)
                },
                status_code=400
            )

    selected_tag_ids = set(tag_ids)

    crud.update_article(
        db,
        article_id,
        new_article_title=article_title,
        new_content=content
    )

    # Удаляем теги, которые администратор снял
    for tag_id in old_tag_ids - selected_tag_ids:
        crud.remove_tag_from_article(db, article_id, tag_id)

    # Добавляем новые выбранные теги
    tags_to_add = selected_tag_ids - old_tag_ids

    if tags_to_add:
        crud.add_tags_to_article(
            db,
            article_id,
            list(tags_to_add)
        )

    return RedirectResponse(
        url=f"/web/articles/{article_id}",
        status_code=303
    )

@router.post("/articles/{article_id}/delete")
def web_delete_article(
    article_id: int,
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    try:
        crud.delete_article(db, article_id)
    except (ValueError, LookupError) as e:
        raise HTTPException(status_code=404, detail=str(e))

    return RedirectResponse(
        url="/web/",
        status_code=303
    )

# Страница личного кабинета
@router.get("/profile", response_class=HTMLResponse)
def web_profile(
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_web_user)
):
    if current_user is None:
        return RedirectResponse(url="/web/login", status_code=303)
    
    subscriptions = crud.get_user_notification_settings(
        db, current_user.user_id
    )

    all_tags = crud.get_all_tags(db)

    subscribed_tag_ids = {
        tag.tag_id for tag, notification in subscriptions
    }

    available_tags = [
        tag for tag in all_tags
        if tag.tag_id not in subscribed_tag_ids
    ]

    liked_articles = crud.get_user_likes(db, current_user.user_id)

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "user": current_user,
            "subscriptions": subscriptions,
            "available_tags": available_tags,
            "liked_articles": liked_articles,
            "user_id": current_user.user_id
        }
    )

# Подписка на тег
@router.post("/profile/subscribe")
def web_subscribe_to_tag(
    tag_id: int = Form(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        crud.subscribe_to_tag(db, current_user.user_id, tag_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return RedirectResponse("/web/profile", status_code=303)

# Отписка от тега
@router.post("/profile/unsubscribe")
def web_unsubscribe_from_tag(
    tag_id: int = Form(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        crud.unsubscribe_from_tag(db, current_user.user_id, tag_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return RedirectResponse("/web/profile", status_code=303)

# Изменение настройки уведомлений
@router.post("/profile/notifications")
def web_update_notifications(
    tag_id: int = Form(...),
    enabled: bool = Form(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        crud.set_notification(
            db,
            current_user.user_id,
            tag_id,
            enabled
        )
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return RedirectResponse("/web/profile", status_code=303)

@router.post("/profile/edit")
def web_edit_profile(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(default=""),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        crud.update_user(
            db,
            current_user.user_id,
            new_username=username,
            new_email=email,
            new_password=password if password else None
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return RedirectResponse(
        url="/web/profile",
        status_code=303
    )

@router.post("/articles/{article_id}/like")
def web_like_article(
    article_id: int,
    request: Request,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        crud.like_article(db, current_user.user_id, article_id)
    except (ValueError, LookupError) as e:
        raise HTTPException(status_code=404, detail=str(e))

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        article = crud.get_article_by_id(db, article_id)
        return JSONResponse({
            "is_liked": True,
            "likes_count": len(article.liked_by)
        })

    return RedirectResponse(
        url=f"/web/articles/{article_id}",
        status_code=303
    )

@router.post("/articles/{article_id}/unlike")
def web_unlike_article(
    article_id: int,
    request: Request,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        crud.unlike_article(db, current_user.user_id, article_id)
    except (ValueError, LookupError) as e:
        raise HTTPException(status_code=404, detail=str(e))

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        article = crud.get_article_by_id(db, article_id)
        return JSONResponse({
            "is_liked": False,
            "likes_count": len(article.liked_by)
        })

    return RedirectResponse(
        url=f"/web/articles/{article_id}",
        status_code=303
    )