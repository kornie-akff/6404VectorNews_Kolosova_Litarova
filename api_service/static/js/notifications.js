
const websocketData = document.getElementById("websocket-data");

// Создаём контейнер для уведомлений
let notificationContainer = document.getElementById("notification-container");

if (!notificationContainer) {
    notificationContainer = document.createElement("div");
    notificationContainer.id = "notification-container";
    document.body.appendChild(notificationContainer);
}

function showNotification(message, articleId) {
    const notification = document.createElement("div");
    notification.className = "notification-toast";

    const icon = document.createElement("div");
    icon.className = "notification-icon";
    icon.textContent = "🔔";

    const content = document.createElement("div");
    content.className = "notification-content";

    const title = document.createElement("div");
    title.className = "notification-title";
    title.textContent = "Новая статья!";

    const text = document.createElement("div");
    text.className = "notification-message";
    text.textContent = message;

    content.appendChild(title);
    content.appendChild(text);

    const closeButton = document.createElement("button");
    closeButton.className = "notification-close";
    closeButton.type = "button";
    closeButton.textContent = "×";
    closeButton.setAttribute("aria-label", "Закрыть уведомление");

    closeButton.addEventListener("click", function (event) {
        event.stopPropagation();
        notification.remove();
    });

    notification.appendChild(icon);
    notification.appendChild(content);
    notification.appendChild(closeButton);

    // Переход к статье по клику на уведомление
    notification.addEventListener("click", function () {
        window.location.href = `/web/articles/${articleId}`;
    });

    notification.style.cursor = "pointer";
    notification.title = "Открыть статью";

    notificationContainer.appendChild(notification);

    setTimeout(function () {
        notification.remove();
    }, 5000);
}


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
                showNotification(data.message, data.article_id);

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
