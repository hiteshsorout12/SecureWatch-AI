from flask import Blueprint
from flask import send_file
from flask import jsonify

from services.evidence_folder import resolve_evidence_path

image_bp = Blueprint(
    "image",
    __name__
)


@image_bp.route(
    "/image/<path:image_path>"
)
def get_image(image_path):

    safe_path = resolve_evidence_path(image_path)

    if safe_path is None or not safe_path.exists():

        return jsonify({
            "error": "Image not found"
        }), 404

    return send_file(
        str(safe_path),
        mimetype="image/jpeg"
    )


@image_bp.route(
    "/video/<path:video_path>"
)
def get_video(video_path):

    safe_path = resolve_evidence_path(video_path)

    if safe_path is None or not safe_path.exists():

        return jsonify({
            "error": "Video not found"
        }), 404

    return send_file(
        str(safe_path),
        mimetype="video/mp4"
    )


@image_bp.route("/audio/<path:audio_path>")
def get_audio(audio_path):

    safe_path = resolve_evidence_path(audio_path)

    if safe_path is None or not safe_path.exists():

        return jsonify({
            "error": "Audio not found"
        }), 404

    return send_file(
        str(safe_path),
        mimetype="audio/wav"
    )