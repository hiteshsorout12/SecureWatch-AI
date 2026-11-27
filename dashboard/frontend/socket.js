// ==========================================
// SecureWatch AI
// Socket Core
// ==========================================

let socket = null;

let socketConnectedFlag = false;

let reconnectCount = 0;

let heartbeatTimer = null;

let reconnectTimer = null;

let pingStart = 0;

let latency = 0;


// ==========================================
// Initialize Socket
// ==========================================

function initializeSocket() {

    if (typeof io === "undefined") {

        console.error(

            "❌ Socket.IO library not loaded."

        );

        return;

    }

    if (

        socket &&

        socket.connected

    ) {

        console.log(

            "Socket already connected."

        );

        return;

    }

    console.log(

        "📡 Connecting to SecureWatch..."

    );

    socket = io(API, {

        transports: [

            "websocket",

            "polling"

        ],

        upgrade: true,

        rememberUpgrade: true,

        reconnection: true,

        reconnectionAttempts: Infinity,

        reconnectionDelay: 1000,

        reconnectionDelayMax: 10000,

        randomizationFactor: 0.5,

        timeout: 20000,

        autoConnect: true,

        forceNew: false

    });

    registerSocketEvents();

}

// ==========================================
// Start Heartbeat
// ==========================================

function startHeartbeat() {

    stopHeartbeat();

    heartbeatTimer = setInterval(

        () => {

            if (

                socketConnected()

            ) {

                pingStart = Date.now();

                emit(

                    "heartbeat",

                    {

                        page: window.location.pathname,

                        timestamp: pingStart

                    }

                );

            }

        },

        10000

    );

}


// ==========================================
// Stop Heartbeat
// ==========================================

function stopHeartbeat() {

    if (

        heartbeatTimer

    ) {

        clearInterval(

            heartbeatTimer

        );

        heartbeatTimer = null;

    }

}


// ==========================================
// Update Connection Status
// ==========================================

function updateConnectionStatus(connected) {

    socketConnectedFlag = connected;

    const status = document.getElementById(
        "trackingStatus"
    );

    if (status) {

        status.textContent = connected
            ? "🟢 LIVE"
            : "🔴 OFFLINE";

    }

    const dot = document.getElementById(
        "statusDot"
    );

    if (dot) {

        dot.classList.remove(
            "online",
            "offline"
        );

        dot.classList.add(

            connected

                ? "online"

                : "offline"

        );

    }

}

// ==========================================
// Register All Socket Events
// ==========================================

function registerSocketEvents() {

    // =====================================
    // Connected
    // =====================================

    socket.on(

        "connect",

        () => {

            console.log("🟢 Socket Connected");

            reconnectCount = 0;

            updateConnectionStatus(true);

            startHeartbeat();

            if (typeof notifyConnected === "function")
                notifyConnected();

        }

    );



    // =====================================
    // Disconnect
    // =====================================

    socket.on(

        "disconnect",

        (reason) => {

            console.warn(

                "Socket Disconnected:",

                reason

            );

            updateConnectionStatus(false);

            stopHeartbeat();

            latency = 0;

            const ping = document.getElementById(

                "latency"

            );

            if (ping) {

                ping.textContent =

                    "--";

            }

            if (typeof notifyDisconnected === "function")
                notifyDisconnected();

        }

    );



    // =====================================
    // Reconnecting
    // =====================================

    socket.io.on(

        "reconnect_attempt",

        () => {

            reconnectCount++;

            console.log(

                `Reconnect Attempt ${reconnectCount}`

            );

        }

    );



    // =====================================
    // Reconnected
    // =====================================

    socket.io.on(

        "reconnect",

        () => {

            console.log(

                "🟢 Socket Reconnected"

            );

            updateConnectionStatus(true);

            startHeartbeat();

            if (typeof notifyReconnected === "function")
                notifyReconnected();

        }

    );



    // =====================================
    // Connection Error
    // =====================================

    socket.on(

        "connect_error",

        (error) => {

            console.error(

                "Socket Error:",

                error

            );

        }

    );



    // =====================================
    // Heartbeat Response
    // =====================================

    socket.on(

        "heartbeat",

        () => {

            latency = Date.now() - pingStart;

            console.log(

                `Heartbeat ${latency} ms`

            );

            const ping = document.getElementById(

                "latency"

            );

            if (ping) {

                ping.textContent =

                    latency + " ms";

            }

        }

    );



    // =====================================
    // Device Status
    // =====================================

    socket.on(

        "device_status",

        (status) => {

            console.log(

                "Device Status",

                status

            );

            if (typeof loadStatus === "function")
                loadStatus();

        }

    );



    // =====================================
    // Location
    // =====================================

    socket.on(

        "location_update",

        (location) => {

            console.log(

                "📍 Location",

                location

            );

            if (

                typeof updateLiveLocation ===

                "function"

            ) {

                updateLiveLocation(location);

                const tracking = document.getElementById(

                    "trackingStatus"

                );

                if (tracking) {

                    tracking.textContent =

                        "🛰 GPS ACTIVE";

                }

            }

        }

    );



    // =====================================
    // Security Alerts
    // =====================================

    socket.on(

        "security_alert",

        (alert) => {

            console.log(

                "🚨 Alert",

                alert

            );

            if (

                typeof showNotification ===

                "function"

            ) {

                showNotification(

                    alert.title,

                    alert.message,

                    alert.level

                );

            }

            if (

                typeof loadAlerts ===

                "function"

            )

                loadAlerts();

            if (

                typeof loadTimeline ===

                "function"

            )

                loadTimeline();

        }

    );



    // =====================================
    // Evidence
    // =====================================

    socket.on(

        "new_evidence",

        async (evidence) => {

            console.log(

                "📸 Evidence",

                evidence

            );

            if (

                evidence.image

            ) {

                const image = document.getElementById(

                    "latestEvidence"

                );

                if (image) {

                    image.src =

                        evidence.image;

                }

            }

            if (

                evidence.title

            ) {

                const title = document.getElementById(

                    "evidenceTitle"

                );

                if (title) {

                    title.textContent =

                        evidence.title;

                }

            }

            if (

                evidence.time

            ) {

                const time = document.getElementById(

                    "evidenceTime"

                );

                if (time) {

                    time.textContent =

                        evidence.time;

                }

            }

            if (

                typeof loadLatestEvidence ===

                "function"

            )

                await loadLatestEvidence();

            if (

                typeof loadAnalytics ===

                "function"

            )

                await loadAnalytics();

            if (

                typeof loadTimeline ===

                "function"

            )

                await loadTimeline();

        }

    );



    // =====================================
    // Analytics
    // =====================================

    socket.on(

        "analytics_update",

        () => {

            console.log(

                "Analytics Updated"

            );

            if (

                typeof loadAnalytics ===

                "function"

            )

                loadAnalytics();

        }

    );



    // =====================================
    // Timeline
    // =====================================

    socket.on(

        "timeline_update",

        () => {

            if (

                typeof loadTimeline ===

                "function"

            )

                loadTimeline();

        }

    );



    // =====================================
    // Risk
    // =====================================

    socket.on(

        "risk_update",

        () => {

            if (

                typeof loadRiskAnalytics ===

                "function"

            )

                loadRiskAnalytics();

        }

    );



    // =====================================
    // Camera
    // =====================================

    socket.on(

        "camera_update",

        (camera) => {

            console.log(

                "Camera",

                camera

            );

            if (

                typeof updateCameraStatus ===

                "function"

            )

                updateCameraStatus(

                    camera.running

                );

        }

    );



    // =====================================
    // Audio
    // =====================================

    socket.on(

        "audio_status",

        (audio) => {

            console.log(

                "Audio",

                audio

            );

        }

    );



    // =====================================
    // Emergency
    // =====================================

    socket.on(

        "emergency_update",

        async (data) => {

            console.log(

                "🚨 Emergency",

                data

            );

            if (

                typeof setEmergencyMarker ===

                "function"

            ) {

                setEmergencyMarker(

                    data.active

                );

            }

            if (

                typeof checkEmergency ===

                "function"

            )

                await checkEmergency();

            if (

                typeof loadStatus ===

                "function"

            )

                await loadStatus();

        }

    );

}

// ------------------------------------------
// Emit Helper
// ------------------------------------------

function emit(event, data = {}) {

    if (

        !socket ||

        !socketConnected()

    )

        return false;

    socket.emit(

        event,

        data

    );

    return true;

}

// ------------------------------------------
// Connected?
// ------------------------------------------

function socketConnected() {

    return (

        socket &&

        socket.connected &&

        socketConnectedFlag

    );

}

// ------------------------------------------
// Disconnect
// ------------------------------------------

function disconnectSocket() {

    if (!socket)

        return;

    socket.disconnect();

}

// ------------------------------------------
// Reconnect
// ------------------------------------------

function reconnectSocket() {

    if (!socket)

        return;

    socket.connect();

}

// ------------------------------------------
// Console
// ------------------------------------------

console.log(

    "%c📡 Socket Module Loaded",

    "color:#4CAF50;font-size:14px;font-weight:bold"

);