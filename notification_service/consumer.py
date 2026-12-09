import aio_pika
import json
from db.connect import SessionLocal
from db.models import TagSubscription
from db.models.associations import article_tags

RABBITMQ_URL = "amqp://guest:guest@localhost/"
QUEUE_NAME = "article_events"

async def start_consumer(active_connections: dict):
    """Консьюмер: слушает очередь и рассылает уведомления."""
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()
    queue = await channel.declare_queue(QUEUE_NAME, durable=True)

    async def on_message(message: aio_pika.IncomingMessage):
        async with message.process():
            data = json.loads(message.body)
            article_id = data["article_id"]
            print(f"[Consumer] Получено событие: статья {article_id}")

            db = SessionLocal()
            try:
                # Ищем теги статьи
                tag_ids = [row.tag_id for row in db.query(article_tags.c.tag_id).filter(
                    article_tags.c.article_id == article_id).all()]
                if not tag_ids:
                    return

                # Ищем подписчиков
                subs = db.query(TagSubscription).filter(
                    TagSubscription.tag_id.in_(tag_ids),
                    TagSubscription.is_notification_on == True
                ).all()

                # тправляем WebSocket-уведомления
                for sub in subs:
                    if sub.user_id in active_connections:
                        for ws in active_connections[sub.user_id]:
                            try:
                                await ws.send_json({
                                    "type": "new_article",
                                    "article_id": article_id,
                                    "message": "Новая статья по вашей подписке!"
                                })
                            except Exception:
                                pass
            finally:
                db.close()

    await queue.consume(on_message)
    print("[Consumer] Начал слушать очередь.")
    return connection