from flask import Blueprint

from camera.audio_manager import audio_manager


live_audio_bp = Blueprint(
    "live_audio",
    __name__
)


# NOTE: the browser-side "Start/Stop Listening" buttons on the dashboard
# talk to the WebRTC signaling routes (api/webrtc_routes.py), not these -
# that live mic stream starts its own input stream when the peer
# connection opens. These two routes are a separate, simpler mechanism:
# recording the laptop's mic straight to a local .wav file server-side
# (e.g. for a "record a clip right now" trigger from automation/alerts),
# using the AudioManager that already exists in camera/audio_manager.py.
# Previously this file imported a module (camera.live_audio) that had
# been removed from the project, so both routes 404'd/crashed and the
# blueprint was never even registered in app.py.

@live_audio_bp.route(
    "/audio/start",
    methods=["POST"]
)
def start_audio():

    audio_manager.start()

    return {
        "success": True,
        "message": "Audio recording started"
    }


@live_audio_bp.route(
    "/audio/stop",
    methods=["POST"]
)
def stop_audio():

    import os
    import time

    os.makedirs("evidence/audio", exist_ok=True)
    filename = f"evidence/audio/manual_{int(time.time())}.wav"

    audio_manager.stop(filename)

    return {
        "success": True,
        "message": "Audio recording saved",
        "file": filename
    }