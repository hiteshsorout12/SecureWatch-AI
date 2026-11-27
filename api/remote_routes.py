from flask import Blueprint

from remote.capture_action import (
    remote_capture
)

from remote.lock_action import (
    remote_lock
)

remote_bp = Blueprint(
    "remote",
    __name__
)

from remote.alarm_action import (
    remote_alarm,
    stop_alarm
)

from remote.panic_action import (
    remote_panic
)

from remote.record_video_action import (
    record_video_only
)

from remote.power_action import (
    remote_shutdown,
    remote_restart,
    remote_sleep
)

from services.auth_service import require_role

@remote_bp.route("/remote/alarm", methods=["POST"])
def alarm_now():

    print("=" * 50)
    print("ALARM API HIT")
    print("=" * 50)

    result = remote_alarm()

    return result

@remote_bp.route("/remote/lock", methods=["POST"])
def lock_now():

    print("=" * 50)
    print("LOCK API HIT")
    print("=" * 50)

    return remote_lock()

@remote_bp.route(
    "/remote/capture",
    methods=["POST"]
)
def capture_now():
    
    result = remote_capture()

    return result

@remote_bp.route(
    "/remote/panic",
    methods=["POST"]
)
def panic_now():

    print(
        "Panic Mode Requested"
    )

    return remote_panic()

@remote_bp.route(
    "/remote/alarm/stop",
    methods=["POST"]
)
def stop_alarm_now():

    print("=" * 50)
    print("STOP ALARM API HIT")
    print("=" * 50)

    return stop_alarm()


@remote_bp.route(
    "/remote/record-video",
    methods=["POST"]
)
def record_video_route():

    return record_video_only()


@remote_bp.route(
    "/remote/shutdown",
    methods=["POST"]
)
@require_role("owner")
def shutdown_now():

    print("=" * 50)
    print("SHUTDOWN API HIT")
    print("=" * 50)

    return remote_shutdown()


@remote_bp.route(
    "/remote/restart",
    methods=["POST"]
)
@require_role("owner")
def restart_now():

    print("=" * 50)
    print("RESTART API HIT")
    print("=" * 50)

    return remote_restart()


@remote_bp.route(
    "/remote/sleep",
    methods=["POST"]
)
def sleep_now():

    print("=" * 50)
    print("SLEEP API HIT")
    print("=" * 50)

    return remote_sleep()