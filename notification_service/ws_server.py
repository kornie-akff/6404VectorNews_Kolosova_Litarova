import asyncio
import json
import websockets
from db.connect import SessionLocal
from db.crud import m2m_relationships
import aio_pika

# --- КОНФИГУРАЦИЯ ---
RABBITMQ_URL = "amqp://guest:guest@localhost/"
QUEUE_NAME = "article_events"
WS_PORT = 8001

# --- ГЛОБАЛЬНЫЙ СЛОВАРЬ ПОДКЛЮЧЕНИЙ ---
# Ключ: user_id (int), Значение: список WebSocket-соединений
active_connections: dict[int, list] = {}


# ==========================================
# 1. ЧАСТЬ WEBSOCKET (Чистый сокет)
# ==========================================
async def ws_handler(websocket):
    """Обработчик подключений WebSocket."""
    # В новой версии websockets путь лежит в websocket.request.path
    path = websocket.request.path 
    print(f"[WS] Попытка подключения по пути: {path}")

    try:
        # Отрезаем "/ws/" и получаем ID пользователя
        user_id = int(path.split("/")[-1])
    except (ValueError, IndexError):
        print(f"[WS] Некорректный путь: {path}")
        await websocket.close()
        return

    # Сохраняем в словарь
    if user_id not in active_connections:
        active_connections[user_id] = []
    active_connections[user_id].append(websocket)
    print(f"[WS] Пользователь {user_id} подключился. Всего соединений: {len(active_connections[user_id])}")

    try:
        # Бесконечный цикл, чтобы не закрывать соединение.
        # Ждем сообщения от клиента (например, ping).
        async for message in websocket:
            pass
    except websockets.ConnectionClosed:
        print(f"[WS] Пользователь {user_id} отключился.")
    finally:
        # Удаляем соединение при отключении
        if user_id in active_connections:
            if websocket in active_connections[user_id]:
                active_connections[user_id].remove(websocket)
            if not active_connections[user_id]:
                del active_connections[user_id]


async def start_ws_server():
    """Запуск WebSocket сервера."""
    async with websockets.serve(ws_handler, "0.0.0.0", WS_PORT):
        print(f"[WS] Сервер запущен на ws://localhost:{WS_PORT}")
        await asyncio.Future()  # Работаем вечно


# ==========================================
# 2. ЧАСТЬ RABBITMQ (Консьюмер)
# ==========================================
async def start_consumer():
    """Подключение к RabbitMQ и прослушивание очереди."""
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()
    queue = await channel.declare_queue(QUEUE_NAME, durable=True)

    async def on_message(message: aio_pika.IncomingMessage):
        async with message.process(requeue=True):
            try:
                data = json.loads(message.body)
                article_id = data["article_id"]
                print(f"[RabbitMQ] Получено событие: статья {article_id}")

                db = SessionLocal()
                try:
                    # Ищем получателей по тегам статьи
                    recipients_map = m2m_relationships.get_notification_recipients_for_article(db, article_id)
                    if not recipients_map:
                        print(f"[RabbitMQ] Нет подписчиков для статьи {article_id}")
                        return

                    # Собираем уникальные ID
                    unique_user_ids = set()
                    for tag_id, users in recipients_map.items():
                        for user in users:
                            unique_user_ids.add(user.user_id)

                    # Рассылаем
                    sent_count = 0
                    for uid in unique_user_ids:
                        if uid in active_connections:
                            for ws in active_connections[uid]:
                                try:
                                    await ws.send(json.dumps({
                                        "type": "new_article",
                                        "article_id": article_id,
                                        "message": "Новая статья по вашей подписке!"
                                    }))
                                    sent_count += 1
                                except Exception as e:
                                    print(f"[WS] Ошибка отправки пользователю {uid}: {e}")
                    
                    print(f"[RabbitMQ] Уведомления отправлены {sent_count} подключениям.")
                finally:
                    db.close()
            except Exception as e:
                print(f"[RabbitMQ] Ошибка обработки: {e}")
                raise e # Пробрасываем ошибку, чтобы requeue=True сработал

    await queue.consume(on_message)
    print("[RabbitMQ] Начали слушать очередь.")
    return connection


# ==========================================
# 3. ГЛАВНАЯ ФУНКЦИЯ (Запуск обоих)
# ==========================================
async def main():
    # Запускаем консьюмер (он работает в фоне)
    mq_connection = await start_consumer()
    
    try:
        # Запускаем WebSocket сервер (он блокирует поток, пока не остановим)
        await start_ws_server()
    finally:
        # Если сервер упал, закрываем соединение с RabbitMQ
        await mq_connection.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nСервис остановлен вручную.")