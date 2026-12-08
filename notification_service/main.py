import json
import aio_pika
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from contextlib import asynccontextmanager
from db.connect import SessionLocal
from db.models import TagSubscription
from db.models.associations import article_tags

active_connections: dict[int, list[WebSocket]] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ПОДКЛЮЧЕНИЕ К RABBITMQ
    connection = await aio_pika.connect_robust("amqp://guest:guest@localhost/")
    channel = await connection.channel()
    queue = await channel.declare_queue("article_events", durable=True)

    async def on_message(message: aio_pika.IncomingMessage):
        async with message.process():
            data = json.loads(message.body)
            article_id = data["article_id"]
            print(f"[Notification] Получено событие: статья {article_id}")

            db = SessionLocal()
            try:
                tag_ids = [row.tag_id for row in db.query(article_tags.c.tag_id).filter(
                    article_tags.c.article_id == article_id).all()]
                if not tag_ids:
                    return

                subs = db.query(TagSubscription).filter(
                    TagSubscription.tag_id.in_(tag_ids),
                    TagSubscription.is_notification_on  == True
                ).all()

                for sub in subs:
                    if sub.user_id in active_connections:
                        for ws in active_connections[sub.user_id]:
                            try:
                                await ws.send_json({
                                    "type": "new_article",
                                    "article_id": article_id,
                                    "message": "Новая статья по вашей подписке!"
                                })
                            except Exception as e: print(f"Ошибка отправки: {e}")
            finally:
                db.close()

    await queue.consume(on_message)
    yield
    await connection.close()

app = FastAPI(lifespan=lifespan)

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await websocket.accept()
    if user_id not in active_connections:
        active_connections[user_id] = []
    active_connections[user_id].append(websocket)
    print(f"[Notification] User {user_id} подключился")
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections[user_id].remove(websocket)
        if not active_connections[user_id]:
            del active_connections[user_id]