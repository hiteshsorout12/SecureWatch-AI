import time

from camera.camera_manager import camera_manager
from liveness_detection.challenge_engine import challenge_engine


def verify_liveness(timeout=10):

    """
    Returns:
        True  -> Live person
        False -> Liveness failed
    """

    camera_manager.start()

    try:

        challenge = challenge_engine.get_challenge()

        print("\n==============================")
        print(f"🧠 Liveness Challenge: {challenge}")
        print("==============================")

        start = time.time()

        while time.time() - start < timeout:

            frame = camera_manager.get_frame()

            if frame is None:

                time.sleep(0.05)

                continue

            result = challenge_engine.verify(

                frame,

                challenge

            )

            if result["live"]:

                print("✅ Liveness Verified")

                return True

            time.sleep(0.05)

        print("❌ Liveness Failed")

        return False

    finally:

        camera_manager.stop()