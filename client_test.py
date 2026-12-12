import asyncio
import websockets
import sys
import json

async def listen(user_id):
    uri = f"ws://localhost:8001/ws/{user_id}"  
    print(f"Подключение к {uri}...")
    try:
        async with websockets.connect(uri) as ws:
            print(f"Успешно подключено как пользователь {user_id}! Ждем уведомлений...")
            while True:
                message = await ws.recv()
                print(f"{message}")

                await ws.send(json.dumps({"status": "received"}))
                print("Отправили ACK на сервер")

    except websockets.ConnectionClosed:
        print("Соединение закрыто сервером.")
    except Exception as e:
        print(f"Ошибка подключения: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Ошибка: Укажи user_id!")
        print("Пример запуска: python client_test.py 7")
        sys.exit(1)

    try:
        user_id = int(sys.argv[1])
        asyncio.run(listen(user_id))
    except ValueError:
        print("Ошибка: user_id должен быть числом (например, 7).")