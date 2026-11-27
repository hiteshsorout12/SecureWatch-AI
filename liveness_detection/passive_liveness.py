import time

from camera.camera_manager import camera_manager
from liveness_detection.blink_detector import detect_blink


def verify_passive_liveness(timeout=10):

    """
    Wait for a natural blink.

    Returns:
        True  -> Live user
        False -> No blink observed
    """

    start = time.time()

    while time.time() - start < timeout:

        frame = camera_manager.get_frame()

        if frame is None:

            time.sleep(0.05)

            continue

        result = detect_blink(frame)

        if result["blink"]:

            print(
                f"👁 Blink Detected "
                f"(Total: {result['total_blinks']})"
            )

            return True

        time.sleep(0.05)

    print("❌ No Blink Detected")

    return False