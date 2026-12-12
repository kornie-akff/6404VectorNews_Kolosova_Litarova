from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from db.connect import get_db
from db import crud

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

@router.get("/articles/{article_id}", response_class=HTMLResponse)
def web_article_detail(
    article_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    article = crud.get_article_by_id(db, article_id)

    return templates.TemplateResponse(
        request=request,
        name="article_detail.html",
        context={
            "article": article
        }
    )