
const websocketData = document.getElementById("websocket-data");

if (websocketData) {
    const userId = websocketData.dataset.userId;

    if (userId) {
        const socket = new WebSocket(
            `ws://${window.location.hostname}:8001/ws/${userId}`
        );

        socket.onopen = function () {
            console.log("WebSocket подключен");
        };

        socket.onmessage = function (event) {
            const data = JSON.parse(event.data);

            if (data.type === "new_article") {
                alert(data.message);

                socket.send(JSON.stringify({
                    status: "received"
                }));
            }
        };

        socket.onclose = function () {
            console.log("WebSocket отключен");
        };

        socket.onerror = function (error) {
            console.error("Ошибка WebSocket:", error);
        };
    }
}
