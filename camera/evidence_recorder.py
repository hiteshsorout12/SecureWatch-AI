import cv2
import os
import shutil
import subprocess
import threading
import time

import soundfile as sf

from camera.video_buffer import video_buffer
from camera.audio_buffer import audio_buffer
from camera.camera_manager import camera_manager


def _find_ffmpeg():
    """Looks for ffmpeg on PATH first (works regardless of how/where it
    was installed), then falls back to the one specific WinGet install
    location this was previously hardcoded to. Returns None if it
    genuinely can't be found, rather than a path that will fail when
    actually used."""

    found = shutil.which("ffmpeg")

    if found:
        return found

    fallback = r"C:\Users\hitesh\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"

    if os.path.isfile(fallback):
        return fallback

    return None


FFMPEG_PATH = _find_ffmpeg()


class EvidenceRecorder:

    def __init__(self):

        self.fps = 20
        self.frame_size = (1280, 720)

    def record(
        self,
        event_folder,
        post_seconds=10
    ):

        print("Recording Evidence...")

        camera_manager.start()

        try:

            temp_video = str(event_folder / "video_temp.mp4")
            temp_audio = str(event_folder / "audio.wav")
            final_video = str(event_folder / "video.mp4")

            writer = cv2.VideoWriter(
                temp_video,
                cv2.VideoWriter_fourcc(*"mp4v"),
                self.fps,
                self.frame_size
            )

            # Save pre-event frames
            for frame in video_buffer.get_frames():
                writer.write(frame)

            # Save post-event frames
            total_frames = post_seconds * self.fps

            for _ in range(total_frames):
                frame = camera_manager.get_frame()
                if frame is not None:
                    writer.write(frame)

                time.sleep(1 / self.fps)

            writer.release()

            # Save audio
            audio = audio_buffer.get_audio()

            sf.write(
                temp_audio,
                audio,
                44100
            )

            if not FFMPEG_PATH:

                # No ffmpeg available anywhere - keep the raw video
                # file (no audio merge) rather than losing the
                # recording entirely and leaving this stuck at
                # "PROCESSING" forever.
                print("⚠️ ffmpeg not found - saving video without merged audio")

                if os.path.exists(temp_video):
                    os.replace(temp_video, final_video)

                return final_video

            # Merge audio and video
            result = subprocess.run(
                [
                    FFMPEG_PATH,
                    "-y",

                    "-i",
                    temp_video,

                    "-i",
                    temp_audio,

                    "-c:v",
                    "libx264",

                    "-preset",
                    "ultrafast",

                    "-pix_fmt",
                    "yuv420p",

                    "-r",
                    "20",

                    "-c:a",
                    "aac",

                    final_video
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            if result.returncode != 0 and not os.path.exists(final_video):

                # ffmpeg ran but failed to produce a merged file - fall
                # back to the raw (audio-less) video rather than ending
                # up with no evidence file at all.
                print(f"⚠️ ffmpeg merge failed (exit {result.returncode}) - saving video without merged audio")

                if os.path.exists(temp_video):
                    os.replace(temp_video, final_video)

            # Cleanup temporary files
            if os.path.exists(temp_video):
                os.remove(temp_video)

            if os.path.exists(temp_audio):
                os.remove(temp_audio)

            print("Evidence Saved")

            return final_video

        finally:

            camera_manager.stop()

            print("Recording Camera Released")

    def record_async(
        self,
        event_folder,
        callback=None,
        post_seconds=10
    ):

        def worker():

            video = None

            try:

                video = self.record(
                    event_folder=event_folder,
                    post_seconds=post_seconds
                )

            except Exception as error:

                # Never let this vanish silently in a dead daemon
                # thread - without this, an unhandled exception here
                # meant the camera never got released AND the event
                # stayed stuck on "PROCESSING" forever, since the
                # callback below would never run.
                print(f"⚠️ Evidence recording failed: {error}")

            finally:

                if callback:
                    callback(video)

        thread = threading.Thread(
            target=worker,
            daemon=True
        )

        thread.start()

        return thread


evidence_recorder = EvidenceRecorder()