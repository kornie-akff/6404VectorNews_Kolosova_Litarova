from fastapi import APIRouter, Request, Depends, HTTPException, Form, Header
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from db.security import verify_password
from db.models.associations import likes
from api_service.dependencies import get_recommender, require_admin, get_current_user
from db.connect import get_db
from db import crud
from notification_service.producer import publish_article_event

router = APIRouter(prefix="/web", tags=["Web Interface"])

templates = Jinja2Templates(directory="api_service/templates")


@router.get("/", response_class=HTMLResponse)
def web_home(request: Request, db: Session = Depends(get_db)):
    articles = crud.get_all_articles(db)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "articles": articles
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
            "tags": tags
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
            "similar_articles": similar_with_titles
        }
    )

@router.get("/login", response_class=HTMLResponse)
def web_login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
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
            context={"error": "Неверный логин или пароль"},
            status_code=401
        )

    if not user.is_active:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Пользователь деактивирован"},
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