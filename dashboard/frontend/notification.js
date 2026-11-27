// ==========================================
// SecureWatch AI
// notification.js
// ==========================================

// ------------------------------------------
// Show Notification
// ------------------------------------------
let notificationsEnabled = true;

async function loadNotificationSetting() {

    try {

        const response = await fetch(
            `${window.location.origin}/api/settings`,
            {
                headers: getAuthHeaders()
            }
        );

        const settings = await response.json();

        notificationsEnabled =
            settings.notifications;

    }

    catch (e) {

        console.error(
            "Notification Settings Error:",
            e
        );

    }

}

function showNotification(
    title,
    message,
    level = "info"
) {

    if (!notificationsEnabled) {

        return;

    }

    let container = document.getElementById(
        "notificationContainer"
    );

    if (!container) {

        container = document.createElement("div");

        container.id = "notificationContainer";

        container.className = "notification-container";

        document.body.appendChild(container);

    }

    const notification = document.createElement("div");

    notification.className = `notification ${level}`;

    let icon = "ℹ️";

    switch (level) {

        case "success":
            icon = "✅";
            break;

        case "warning":
            icon = "⚠️";
            break;

        case "danger":
        case "error":
            icon = "🚨";
            break;

        default:
            icon = "ℹ️";

    }

    notification.innerHTML = `

        <div class="notification-header">

            <span class="notification-icon">

                ${icon}

            </span>

            <strong>

                ${title}

            </strong>

        </div>

        <div class="notification-body">

            ${message}

        </div>

    `;

    container.appendChild(notification);

    // -----------------------------
    // Browser/Desktop Notification
    // -----------------------------

    if (

        notificationsEnabled &&

        "Notification" in window &&

        Notification.permission === "granted"

    ) {

        new Notification(

            `${icon} ${title}`,

            {

                body: message,

                icon: "/favicon.ico"

            }

        );

    }

    requestAnimationFrame(() => {

        notification.classList.add("show");

    });

    setTimeout(() => {

        notification.classList.remove("show");

        notification.classList.add("hide");

        setTimeout(() => {

            notification.remove();

        }, 300);

    }, 4500);

}

// ------------------------------------------
// Shortcut Methods
// ------------------------------------------

function notifySuccess(title, message) {

    showNotification(
        title,
        message,
        "success"
    );

}

function notifyWarning(title, message) {

    showNotification(
        title,
        message,
        "warning"
    );

}

function notifyError(title, message) {

    showNotification(
        title,
        message,
        "error"
    );

}

function notifyInfo(title, message) {

    showNotification(
        title,
        message,
        "info"
    );

}

// ------------------------------------------
// Loading Notification
// ------------------------------------------

function showLoading(message = "Loading...") {

    showNotification(

        "SecureWatch AI",

        message,

        "info"

    );

}

// ------------------------------------------
// Connection Notifications
// ------------------------------------------

function notifyConnected() {

    notifySuccess(

        "Connected",

        "Live monitoring connected."

    );

}

function notifyDisconnected() {

    notifyWarning(

        "Disconnected",

        "Waiting for SecureWatch server..."

    );

}

function notifyReconnected() {

    notifySuccess(

        "Reconnected",

        "Real-time monitoring restored."

    );

}

// ------------------------------------------
// Emergency Notification
// ------------------------------------------

function notifyEmergency(message) {

    notifyError(

        "Emergency",

        message

    );

}

// ------------------------------------------
// Request Browser Permission
// ------------------------------------------

if (

    "Notification" in window

) {

    Notification.requestPermission()

        .then(permission => {

            console.log(

                "Notification Permission:",

                permission

            );

        });

}

// ------------------------------------------
// Console
// ------------------------------------------
loadNotificationSetting();
console.log(

    "%c🔔 Notification Module Loaded",

    "color:#00c853;font-weight:bold;font-size:14px"

);
