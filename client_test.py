import asyncio
import websockets

async def listen():
    uri = "ws://localhost:8001/ws/3"  # Подключаемся как пользователь с ID 3
    print(f"Подключение к {uri}...")
    async with websockets.connect(uri) as ws:
        print("Успешно подключено! Ждем уведомлений...")
        while True:
            message = await ws.recv()
            print(f"🔔 {message}")

asyncio.run(listen())