from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from contextlib import asynccontextmanager
from notification_service.consumer import start_consumer # <-- Импорт консьюмера

active_connections: dict[int, list[WebSocket]] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Запускаем консьюмер, передавая ему словарь подключений
    connection = await start_consumer(active_connections)
    yield
    # При выключении закрываем соединение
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