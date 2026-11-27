from camera.camera_manager import camera_manager
import time


class SharedCamera:

    def __init__(self):

        print("SharedCamera INIT START")

        camera_manager.start()

        print("SharedCamera INIT END")

        self.closed = False

    # -------------------------
    # Read Frame
    # -------------------------

    def read(self):

        for _ in range(30):

            frame = camera_manager.get_frame()

            if frame is not None:

                return True, frame

            time.sleep(0.1)

        return False, None

    # -------------------------
    # Release
    # -------------------------

    def release(self):

        if self.closed:
            return

        self.closed = True

        print("SharedCamera Released")

        camera_manager.stop()

    # -------------------------
    # Status
    # -------------------------

    def isOpened(self):

        return camera_manager.is_running()


def open_camera():

    try:

        return SharedCamera()

    except Exception as e:

        print("Camera Error:", e)

        return None