import aio_pika
import json

RABBITMQ_URL = "amqp://guest:guest@localhost/"
QUEUE_NAME = "article_events"

async def publish_article_event(article_id: int):
    """Продюсер: отправляет ID статьи в очередь."""
    try:
        connection = await aio_pika.connect_robust(RABBITMQ_URL)
        async with connection:
            channel = await connection.channel()
            await channel.default_exchange.publish(
                aio_pika.Message(
                    body=json.dumps({"article_id": article_id}).encode()
                ),
                routing_key=QUEUE_NAME,
            )
            print(f"[Producer] Событие для статьи {article_id} отправлено.")
    except Exception as e:
        print(f"[Producer] Ошибка отправки: {e}")