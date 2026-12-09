import aio_pika
import json
from db.connect import SessionLocal
from db.crud import m2m_relationships
from db.models.associations import article_tags

RABBITMQ_URL = "amqp://guest:guest@localhost/"
QUEUE_NAME = "article_events"

async def start_consumer(active_connections: dict):
    """Консьюмер: слушает очередь и рассылает уведомления."""
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()
    queue = await channel.declare_queue(QUEUE_NAME, durable=True)

    async def on_message(message: aio_pika.IncomingMessage):
        async with message.process(requeue=True):
            data = json.loads(message.body)
            article_id = data["article_id"]
            print(f"[Consumer] Получено событие: статья {article_id}")

            db = SessionLocal()
            try:
                recipients_map = m2m_relationships.get_notification_recipients_for_article(db, article_id)

                if not recipients_map:
                    print(f"[Consumer] Нет подписчиков для статьи {article_id}")
                    return

                unique_user_ids = set()
                for tag_id, users in recipients_map.items():
                    for user in users:
                        unique_user_ids.add(user.user_id)

                # Отправляем уведомления
                sent_count = 0
                for user_id in unique_user_ids:
                    if user_id in active_connections:
                        for ws in active_connections[user_id]:
                            try:
                                await ws.send_json({
                                    "type": "new_article",
                                    "article_id": article_id,
                                    "message": "Новая статья по вашей подписке!"
                                })
                                sent_count += 1
                            except Exception as e:
                                print(f"[Consumer] Ошибка отправки WebSocket: {e}")
                
                print(f"[Consumer] Уведомления отправлены {sent_count} онлайн-подключениям.")
                #raise RuntimeError()

            except Exception as e:
                print(f"[Consumer] Ошибка обработки сообщения: {e}")
                raise e
            finally:
                db.close()

    await queue.consume(on_message)
    print("[Consumer] Начат прием сообщений из RabbitMQ.")
    return connection