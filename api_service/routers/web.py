from fastapi import APIRouter, Request, Depends, HTTPException, Form, Header
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from db.models.associations import likes
from api_service.dependencies import get_recommender, require_admin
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
    admin=Depends(require_admin)
):
    return templates.TemplateResponse(
        request=request,
        name="article_create.html",
        context={
            "user_id": admin.user_id
        }
    )

@router.post("/articles/create")
async def web_create_article(
    article_title: str = Form(...),
    content: str = Form(...),
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    article = crud.create_article(
        db,
        article_title,
        content,
        author_id=admin.user_id,
        tag_ids=[]
    )

    await publish_article_event(article.article_id)

    return RedirectResponse(
        url=f"/web/articles/{article.article_id}?user_id={admin.user_id}",
        status_code=303
    )

    
@router.get("/articles/{article_id}", response_class=HTMLResponse)
def web_article_detail(
    article_id: int,
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    recommender=Depends(get_recommender)
):
    try:
        article = crud.get_article_by_id(db, article_id)
        current_user = crud.get_user_by_id(db, user_id)

        if not current_user.is_active:
            raise HTTPException(403, "Пользователь деактивирован")

    except (ValueError, LookupError) as e:
        raise HTTPException(404, str(e))

    all_likes_db = db.query(
        likes.c.user_id,
        likes.c.article_id
    ).all()

    likes_list = [
        {
            "user_id": row.user_id,
            "article_id": row.article_id
        }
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
            "similar_articles": similar_with_titles,
            "user_id": user_id
        }
    )