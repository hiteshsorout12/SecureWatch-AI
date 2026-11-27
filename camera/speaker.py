import queue
import threading

import sounddevice as sd


class Speaker:

    def __init__(self):

        self.sample_rate = 48000

        self.channels = 1

        self.blocksize = 960

        self.running = False

        self.audio_queue = queue.Queue(maxsize=200)

        self.stream = None

        self.thread = None

    # -------------------------------
    # Start Speaker
    # -------------------------------

    def start(self):

        if self.running:

            return

        self.running = True

        self.stream = sd.RawOutputStream(

            samplerate=self.sample_rate,

            channels=self.channels,

            dtype="int16",

            blocksize=self.blocksize

        )

        self.stream.start()

        self.thread = threading.Thread(

            target=self.play_loop,

            daemon=True

        )

        self.thread.start()

        print("Speaker Started")

    # -------------------------------
    # Stop Speaker
    # -------------------------------

    def stop(self):

        if not self.running:

            return

        self.running = False

        if self.thread:

            self.thread.join(timeout=1)

        if self.stream:

            self.stream.stop()

            self.stream.close()

            self.stream = None

        while not self.audio_queue.empty():

            try:

                self.audio_queue.get_nowait()

            except:

                break

        print("Speaker Stopped")

    # -------------------------------
    # Play Loop
    # -------------------------------

    def play_loop(self):

        while self.running:

            try:

                chunk = self.audio_queue.get(timeout=1)

                self.stream.write(chunk)

            except queue.Empty:

                continue

            except Exception as e:

                print("Speaker Error:", e)

    # -------------------------------
    # Receive Audio
    # -------------------------------

    def write(self, data):

        if not self.running:

            self.start()

        try:
            
            if len(data) == 0:
                return

            self.audio_queue.put_nowait(data)

        except queue.Full:

            pass


speaker = Speaker()