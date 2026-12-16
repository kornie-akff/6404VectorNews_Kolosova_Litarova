import asyncio
import json
import websockets
from db.connect import SessionLocal
from db.crud import m2m_relationships
import aio_pika
import pickle
import os

RABBITMQ_URL = os.getenv("RABBITMQ_URL")
QUEUE_NAME = "article_events"
WS_PORT = int(os.getenv("WS_PORT", "8001"))

active_connections: dict[int, list[websockets.WebSocketServerProtocol]] = {}

async def ws_handler(websocket):
    """Обработчик подключений WebSocket."""
    path = websocket.path
    print(f"[WS] Подключение по пути: {path}")

    try:
        user_id_str = path.split("/")[-1]
        if not user_id_str.isdigit():
            print(f"[WS] Ошибка: user_id должен быть числом. Получено: {user_id_str}")
            await websocket.close()
            return
        user_id = int(user_id_str)
    except (ValueError, IndexError):
        await websocket.close()
        return
    
    if user_id not in active_connections:
        active_connections[user_id] = []
    active_connections[user_id].append(websocket)
    print(f"[WS] Пользователь {user_id} подключился. Всего соединений: {len(active_connections[user_id])}")

    try:
        async for message in websocket:
            data = json.loads(message)
            if data.get("status") == "received":
                print(f"[WS] Получено подтверждение (ACK) от пользователя {user_id}: {data}")
    except websockets.ConnectionClosed:
        print(f"[WS] Пользователь {user_id} отключился.")
    finally:
        if user_id in active_connections:
            if websocket in active_connections[user_id]:
                active_connections[user_id].remove(websocket)
            if not active_connections[user_id]:
                del active_connections[user_id]

async def start_ws_server():
    """Запуск WebSocket сервера."""
    async with websockets.serve(ws_handler, "0.0.0.0", WS_PORT):
        print(f"[WS] Сервер запущен на ws://localhost:{WS_PORT}")
        await asyncio.Future() 

async def start_consumer():
    """Подключение к RabbitMQ с повторными попытками при запуске."""
    while True:
        connection = None
        try:
            connection = await aio_pika.connect_robust(
                RABBITMQ_URL,
                timeout=10
            )
            channel = await connection.channel()
            queue = await channel.declare_queue(QUEUE_NAME, durable=True)

            async def on_message(message: aio_pika.IncomingMessage):
                async with message.process(requeue=True):
                    try:
                        data = pickle.loads(message.body)
                        article_id = data["article_id"]
                        print(f"[RabbitMQ] Получено событие: статья {article_id}")

                        db = SessionLocal()
                        try:
                            recipients_map = m2m_relationships.get_notification_recipients_for_article(db, article_id)
                            if not recipients_map:
                                print(f"[RabbitMQ] Нет подписчиков для статьи {article_id}")
                                return

                            unique_user_ids = set()
                            for tag_id, users in recipients_map.items():
                                for user in users:
                                    unique_user_ids.add(user.user_id)

                            sent_count = 0
                            for uid in unique_user_ids:
                                if uid in active_connections:
                                    for ws in active_connections[uid]:
                                        try:
                                            await ws.send(json.dumps({
                                                "type": "new_article",
                                                "article_id": article_id,
                                                "message": "Новая статья по вашей подписке!"
                                            }, ensure_ascii=False))
                                            sent_count += 1
                                        except Exception as e:
                                            print(f"[WS] Ошибка отправки пользователю {uid}: {e}")
                            
                            print(f"[RabbitMQ] Уведомления отправлены {sent_count} подключениям.")
                        finally:
                            db.close()
                    except Exception as e:
                        print(f"[RabbitMQ] Ошибка обработки: {e}")
                        raise e

            await queue.consume(on_message)
            print("[RabbitMQ] Начали слушать очередь.")
            return connection
        
        except Exception as e:
            print(f"[RabbitMQ] Не удалось подключиться: {e}")
            if connection is not None:
                await connection.close()
            print("[RabbitMQ] Повторная попытка через 5 секунд...")
            await asyncio.sleep(5)

async def main():
    mq_connection = await start_consumer()
    
    try:
        await start_ws_server()
    finally:
        await mq_connection.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nСервис остановлен вручную.")