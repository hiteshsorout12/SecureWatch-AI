from socket_manager import socketio

from services.dashboard_notifier import (
    notify_dashboard
)


# =====================================================
# Internal Emit
# =====================================================

def _emit(event_name, payload):

    try:

        if getattr(
            socketio,
            "server",
            None
        ) is None:

            notify_dashboard()

            return False

        socketio.emit(

            event_name,

            payload,

            broadcast=True

        )

        print(
            f"📡 Socket Event -> {event_name}"
        )

        return True

    except Exception as e:

        print(
            f"Socket Error: {e}"
        )

        notify_dashboard()

        return False


# =====================================================
# Alerts
# =====================================================

def send_live_alert(

    title,

    message,

    level="info"

):

    return _emit(

        "security_alert",

        {

            "title": title,

            "message": message,

            "level": level

        }

    )


# =====================================================
# Device
# =====================================================

def publish_device_status(status):

    return _emit(

        "device_status",

        status

    )


# =====================================================
# Live Location
# =====================================================

def publish_location(location):

    return _emit(

        "location_update",

        location

    )


# =====================================================
# Evidence
# =====================================================

def publish_evidence(evidence):

    return _emit(

        "new_evidence",

        evidence

    )


# =====================================================
# Security Events
# =====================================================

def publish_event(event):

    return _emit(

        "security_event",

        event

    )


# =====================================================
# Risk
# =====================================================

def publish_risk(risk):

    return _emit(

        "risk_update",

        risk

    )


# =====================================================
# Notification
# =====================================================

def publish_notification(notification):

    return _emit(

        "notification",

        notification

    )


# =====================================================
# Audio
# =====================================================

def publish_audio_status(audio):

    return _emit(

        "audio_status",

        audio

    )


# =====================================================
# Camera
# =====================================================

def publish_camera(camera):

    return _emit(

        "camera_update",

        camera

    )


# =====================================================
# Analytics
# =====================================================

def publish_analytics():

    return _emit(

        "analytics_update",

        {}

    )


# =====================================================
# Timeline
# =====================================================

def publish_timeline():

    return _emit(

        "timeline_update",

        {}

    )


# =====================================================
# Emergency
# =====================================================

def publish_emergency(active):

    return _emit(

        "emergency_update",

        {

            "active": active

        }

    )


# =====================================================
# Health
# =====================================================

def publish_health(health):

    return _emit(

        "health_update",

        health

    )


# =====================================================
# System Status
# =====================================================

def publish_system(system):

    return _emit(

        "system_update",

        system

    )