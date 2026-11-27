import cv2
import threading
import time


class CameraManager:

    def __init__(self):

        self.camera = None
        self.frame = None

        self.lock = threading.RLock()

        self.running = False
        self.starting = False

        self.thread = None

        self.clients = 0

    # ------------------------------------
    # Start Camera
    # ------------------------------------

    def start(self):

        with self.lock:

            self.clients += 1

            if self.running:

                print("Camera already running")
                return

            if self.starting:

                print("Camera is already starting")
                return

            self.starting = True

        print("Opening Camera...")

        camera = cv2.VideoCapture(
            0,
            cv2.CAP_DSHOW
        )

        if not camera.isOpened():

            with self.lock:

                self.clients -= 1
                self.starting = False

            raise Exception(
                "Unable to open webcam."
            )

        camera.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            1280
        )

        camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            720
        )

        camera.set(
            cv2.CAP_PROP_FPS,
            30
        )

        camera.set(
            cv2.CAP_PROP_BUFFERSIZE,
            1
        )

        with self.lock:

            self.camera = camera
            self.frame = None

            self.running = True
            self.starting = False

            self.thread = threading.Thread(
                target=self._reader,
                daemon=True
            )

            self.thread.start()

        start_time = time.time()

        while time.time() - start_time < 3:

            with self.lock:

                if self.frame is not None:

                    print("Camera Ready")
                    return

            time.sleep(0.05)

        print("Camera Started (No Frame Yet)")

    # ------------------------------------
    # Background Reader
    # ------------------------------------

    def _reader(self):

        print("Reader Thread Started")

        while True:

            with self.lock:

                if not self.running:

                    break

                camera = self.camera

            if camera is None:

                break

            success, frame = camera.read()

            if success:

                with self.lock:

                    self.frame = frame.copy()

            else:

                time.sleep(0.05)

        print("Reader Thread Stopped")

    # ------------------------------------
    # Get Latest Frame
    # ------------------------------------

    def get_frame(self):

        with self.lock:

            if self.frame is None:

                return None

            return self.frame.copy()

    # ------------------------------------
    # Stop Camera
    # ------------------------------------

    def stop(self):

        thread = None
        camera = None

        with self.lock:

            if self.clients > 0:

                self.clients -= 1

            if self.clients > 0:

                print(f"Camera still in use ({self.clients} clients)")
                return

            if not self.running:

                return

            self.running = False

            thread = self.thread
            camera = self.camera

            self.thread = None
            self.camera = None
            self.frame = None
            self.starting = False

        if thread is not None:

            thread.join(timeout=2)

        if camera is not None:

            camera.release()

        print("Camera Released")

    # ------------------------------------
    # Status
    # ------------------------------------

    def is_running(self):

        with self.lock:

            return self.running

    # ------------------------------------
    # Client Count
    # ------------------------------------

    def client_count(self):

        with self.lock:

            return self.clients


camera_manager = CameraManager()