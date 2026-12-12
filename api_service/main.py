from fastapi import FastAPI
from api_service.routers import articles, auth, m2m, tags, users, web
import os
from starlette.middleware.sessions import SessionMiddleware

app = FastAPI(title="Новостной портал", version="1.0")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET_KEY"),
    same_site="lax",
    https_only=False
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(articles.router)
app.include_router(tags.router)
app.include_router(m2m.router)
app.include_router(web.router)

@app.get("/")
def root():
    return {"status": "ok", "docs": "/docs"}